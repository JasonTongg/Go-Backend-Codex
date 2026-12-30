// symtool type-checks a Go module (stdlib only: export data from `go list -export`, then go/types)
// and prints every identifier in its own code with what it refers to: library and stdlib names, Go
// builtins, package names, the module's own declarations, parameters and local variables. Positions,
// signatures, parameter and result types all come from the type checker.
//
//	go run . <module dir> [build tags]   > out.json
//
// Test files are included (go list -test): a package's internal tests are checked together with it, an
// external test package (package x_test) on its own. Fields of structs declared inside a function (a table
// test's []struct{...}, var got struct{...}) are owned by Func.name: the type or variable name.
//
// Output: {"symbols": {key: Sym}, "refs": [Ref], "skipped": [Ref]}. Columns are 1-based bytes.
package main

import (
	"encoding/json"
	"fmt"
	"go/ast"
	"go/importer"
	"go/parser"
	"go/token"
	"go/types"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
)

type listPkg struct {
	ImportPath string
	Dir        string
	Export     string
	GoFiles    []string
	ForTest    string
	Module     *struct {
		Path string
		Main bool
	}
}

type Param struct {
	Name string `json:"name"`
	Type string `json:"type"`
}

type Sym struct {
	Key     string  `json:"key"`
	Name    string  `json:"name"`
	Pkg     string  `json:"pkg"`
	PkgName string  `json:"pkgName"`
	Kind    string  `json:"kind"` // func method type const var field pkg param local
	Cat     string  `json:"cat"`  // builtin lib own pkg param local
	Sig     string  `json:"sig"`
	Params  []Param `json:"params"`
	Results []Param `json:"results"`
	Owner   string  `json:"owner,omitempty"` // fields: the struct; locals and params: the function
	Decl    string  `json:"decl,omitempty"`  // own symbols: declaring file, relative to the module
	Type    string  `json:"type,omitempty"`  // fields, params, locals, vars, consts: their type
	Tag     string  `json:"tag,omitempty"`   // fields: the struct tag
}

// Tag is one struct tag literal (the raw string, backticks included) and the field it belongs to.
type Tag struct {
	File  string `json:"file"`
	Line  int    `json:"line"`
	Col   int    `json:"col"` // 1-based byte column of the opening backtick
	Raw   string `json:"raw"`
	Pkg   string `json:"pkg"`
	Owner string `json:"owner"`
	Field string `json:"field"`
	Type  string `json:"type"`  // the field's type
	Under string `json:"under"` // its underlying type: string, int64, struct{...}
}

type Ref struct {
	File string `json:"file"`
	Line int    `json:"line"`
	Col  int    `json:"col"`
	Len  int    `json:"len"`
	Key  string `json:"key"`
	Why  string `json:"why,omitempty"` // skipped only
}

var (
	fset    = token.NewFileSet()
	dir     string
	modPath string
	q       = func(p *types.Package) string { return p.Name() }
	owners  = map[*types.Package]map[*types.Var]string{}
	tags    = map[*types.Var]string{}
	// fields of structs declared inside a function: Func.name (see localStructs)
	localOwner = map[*types.Var]string{}
)

func main() {
	d, _ := filepath.Abs(os.Args[1])
	dir = d
	args := []string{"list", "-test", "-export", "-deps", "-json"}
	if len(os.Args) > 2 {
		args = append(args, "-tags", os.Args[2])
	}
	cmd := exec.Command("go", append(args, "./...")...)
	cmd.Dir = dir
	cmd.Stderr = os.Stderr
	out, err := cmd.Output()
	if err != nil {
		panic(err)
	}
	dec := json.NewDecoder(strings.NewReader(string(out)))
	exports := map[string]string{}
	var mine []listPkg
	for dec.More() {
		var p listPkg
		if err := dec.Decode(&p); err != nil {
			panic(err)
		}
		exports[p.ImportPath] = p.Export
		if p.Module != nil && p.Module.Main && !strings.HasSuffix(p.ImportPath, ".test") {
			mine = append(mine, p)
			modPath = p.Module.Path
		}
	}
	// a package with internal tests is listed twice: plain, and "p [p.test]" with the _test.go files too;
	// keep the second. An external test package is "p_test [p.test]".
	withTests := map[string]bool{}
	for _, p := range mine {
		if p.ForTest != "" && plain(p.ImportPath) == p.ForTest {
			withTests[p.ForTest] = true
		}
	}
	keep := mine[:0]
	for _, p := range mine {
		if p.ForTest == "" && withTests[p.ImportPath] {
			continue
		}
		keep = append(keep, p)
	}
	mine = keep
	imp := importer.ForCompiler(fset, "gc", func(path string) (io.ReadCloser, error) {
		f, ok := exports[path]
		if !ok || f == "" {
			return nil, fmt.Errorf("no export data for %s", path)
		}
		return os.Open(f)
	})
	syms := map[string]*Sym{}
	var refs, skipped []Ref
	var tagList []Tag
	for _, p := range mine {
		var files []*ast.File
		for _, g := range p.GoFiles {
			f, err := parser.ParseFile(fset, filepath.Join(p.Dir, g), nil, parser.ParseComments)
			if err != nil {
				panic(err)
			}
			files = append(files, f)
		}
		info := &types.Info{Uses: map[*ast.Ident]types.Object{}, Defs: map[*ast.Ident]types.Object{}, Implicits: map[ast.Node]types.Object{}}
		info.Types = map[ast.Expr]types.TypeAndValue{}
		pkg, err := (&types.Config{Importer: imp.(types.ImporterFrom)}).Check(plain(p.ImportPath), fset, files, info)
		if err != nil {
			panic(err)
		}
		locals := localKeys(files, info)
		add := func(id *ast.Ident, key string, s *Sym) {
			if _, ok := syms[key]; !ok {
				syms[key] = s
			}
			pos := fset.Position(id.Pos())
			rel, _ := filepath.Rel(dir, pos.Filename)
			refs = append(refs, Ref{File: rel, Line: pos.Line, Col: pos.Column, Len: len(id.Name), Key: key})
		}
		skip := func(id *ast.Ident, why string) {
			pos := fset.Position(id.Pos())
			rel, _ := filepath.Rel(dir, pos.Filename)
			skipped = append(skipped, Ref{File: rel, Line: pos.Line, Col: pos.Column, Len: len(id.Name), Key: id.Name, Why: why})
		}
		// struct tags: every field with a tag, in named struct types and in structs declared inside functions
		tagList = append(tagList, localStructs(files, info, pkg)...)
		for _, f := range files {
			ast.Inspect(f, func(n ast.Node) bool {
				if _, ok := n.(*ast.FuncDecl); ok {
					return false // structs inside functions: localStructs
				}
				ts, ok := n.(*ast.TypeSpec)
				if !ok {
					return true
				}
				st, ok := ts.Type.(*ast.StructType)
				if !ok {
					return true
				}
				for _, fl := range st.Fields.List {
					if fl.Tag == nil || len(fl.Names) == 0 {
						continue
					}
					pos := fset.Position(fl.Tag.Pos())
					rel, _ := filepath.Rel(dir, pos.Filename)
					t := info.Defs[fl.Names[0]].Type()
					tagList = append(tagList, Tag{File: rel, Line: pos.Line, Col: pos.Column, Raw: fl.Tag.Value, Pkg: pkg.Path(),
						Owner: ts.Name.Name, Field: fl.Names[0].Name, Type: types.TypeString(t, q), Under: types.TypeString(t.Underlying(), q)})
				}
				return true
			})
		}
		for _, f := range files {
			// the package clause names the package being written
			key, s := pkgSym(pkg, pkg.Name())
			add(f.Name, key, s)
		}
		seen := map[*ast.Ident]bool{}
		handle := func(id *ast.Ident, obj types.Object) {
			if seen[id] {
				return
			}
			seen[id] = true
			if id.Name == "_" {
				skip(id, "blank")
				return
			}
			if obj == nil {
				skip(id, "no object (type switch symbol)")
				return
			}
			key, s := describe(obj, locals)
			if s == nil {
				skip(id, "unsupported")
				return
			}
			add(id, key, s)
		}
		for id, obj := range info.Defs {
			if id == nil {
				continue
			}
			isClause := false
			for _, f := range files {
				if f.Name == id {
					isClause = true
				}
			}
			if !isClause {
				handle(id, obj)
			}
		}
		for id, obj := range info.Uses {
			handle(id, obj)
		}
	}
	sortRefs := func(rs []Ref) {
		sort.Slice(rs, func(i, j int) bool {
			a, b := rs[i], rs[j]
			if a.File != b.File {
				return a.File < b.File
			}
			if a.Line != b.Line {
				return a.Line < b.Line
			}
			return a.Col < b.Col
		})
	}
	sortRefs(refs)
	sortRefs(skipped)
	json.NewEncoder(os.Stdout).Encode(map[string]any{"symbols": syms, "refs": refs, "skipped": skipped, "tags": tagList})
}

// plain drops the " [p.test]" that go list -test adds to a test variant's import path
func plain(path string) string {
	if i := strings.Index(path, " ["); i >= 0 {
		return path[:i]
	}
	return path
}

// localStructs names the structs declared inside functions: Func.T for type T struct{...}, Func.v for
// var v struct{...} or v := []struct{...}{...}, and Func.v.F for a struct nested in field F. It records the
// owner and tag of every field, and returns the tags for the tag popups.
func localStructs(files []*ast.File, info *types.Info, pkg *types.Package) []Tag {
	var out []Tag
	var visit func(st *ast.StructType, owner string)
	visit = func(st *ast.StructType, owner string) {
		for _, fl := range st.Fields.List {
			tag := ""
			if fl.Tag != nil {
				tag, _ = strconv.Unquote(fl.Tag.Value)
			}
			for _, nm := range fl.Names {
				v, ok := info.Defs[nm].(*types.Var)
				if !ok {
					continue
				}
				localOwner[v] = owner
				tags[v] = tag
				if fl.Tag != nil && nm == fl.Names[0] {
					pos := fset.Position(fl.Tag.Pos())
					rel, _ := filepath.Rel(dir, pos.Filename)
					out = append(out, Tag{File: rel, Line: pos.Line, Col: pos.Column, Raw: fl.Tag.Value, Pkg: pkg.Path(),
						Owner: owner, Field: nm.Name, Type: types.TypeString(v.Type(), q), Under: types.TypeString(v.Type().Underlying(), q)})
				}
			}
			t := fl.Type
			for {
				if x, ok := t.(*ast.StarExpr); ok {
					t = x.X
				} else if x, ok := t.(*ast.ArrayType); ok {
					t = x.Elt
				} else {
					break
				}
			}
			if inner, ok := t.(*ast.StructType); ok && len(fl.Names) > 0 {
				visit(inner, owner+"."+fl.Names[0].Name)
			}
		}
	}
	for _, f := range files {
		for _, d := range f.Decls {
			fd, ok := d.(*ast.FuncDecl)
			if !ok || fd.Body == nil {
				continue
			}
			var stack []ast.Node
			ast.Inspect(fd.Body, func(n ast.Node) bool {
				if n == nil {
					stack = stack[:len(stack)-1]
					return true
				}
				if st, ok := n.(*ast.StructType); ok {
					label := "struct"
					for i := len(stack) - 1; i >= 0; i-- {
						switch x := stack[i].(type) {
						case *ast.TypeSpec:
							label = x.Name.Name
						case *ast.ValueSpec:
							label = x.Names[0].Name
						case *ast.AssignStmt:
							if id, ok := x.Lhs[0].(*ast.Ident); ok {
								label = id.Name
							}
						default:
							continue
						}
						break
					}
					visit(st, fd.Name.Name+"."+label)
					return false
				}
				stack = append(stack, n)
				return true
			})
		}
	}
	return out
}

// localKeys names every parameter and local variable by its function: pkg.Func.name, or
// pkg.(Recv).Method.name; a second variable with the same name and another type gets #2.
func localKeys(files []*ast.File, info *types.Info) map[*types.Var][2]string {
	out := map[*types.Var][2]string{}
	for _, f := range files {
		for _, d := range f.Decls {
			// parameters named in interface methods: pkg.Iface.Method.name
			if gd, ok := d.(*ast.GenDecl); ok {
				for _, sp := range gd.Specs {
					ts, ok := sp.(*ast.TypeSpec)
					if !ok {
						continue
					}
					it, ok := ts.Type.(*ast.InterfaceType)
					if !ok {
						continue
					}
					for _, m := range it.Methods.List {
						ft, ok := m.Type.(*ast.FuncType)
						if !ok || len(m.Names) == 0 {
							continue
						}
						for _, l := range []*ast.FieldList{ft.Params, ft.Results} {
							if l == nil {
								continue
							}
							for _, fl := range l.List {
								for _, nm := range fl.Names {
									if v, ok := info.Defs[nm].(*types.Var); ok {
										out[v] = [2]string{v.Pkg().Path() + "." + ts.Name.Name + "." + m.Names[0].Name + "." + nm.Name, "param"}
									}
								}
							}
						}
					}
				}
				continue
			}
			fd, ok := d.(*ast.FuncDecl)
			if !ok {
				continue
			}
			fn := fd.Name.Name
			if fd.Recv != nil && len(fd.Recv.List) > 0 {
				t := fd.Recv.List[0].Type
				if st, ok := t.(*ast.StarExpr); ok {
					t = st.X
				}
				if id, ok := t.(*ast.Ident); ok {
					fn = id.Name + "." + fn
				}
			}
			params := map[*ast.Ident]bool{}
			ast.Inspect(fd, func(n ast.Node) bool {
				var ft *ast.FuncType
				switch x := n.(type) {
				case *ast.FuncDecl:
					ft = x.Type
					if x.Recv != nil {
						for _, fl := range x.Recv.List {
							for _, nm := range fl.Names {
								params[nm] = true
							}
						}
					}
				case *ast.FuncLit:
					ft = x.Type
				}
				if ft != nil {
					for _, l := range []*ast.FieldList{ft.Params, ft.Results} {
						if l == nil {
							continue
						}
						for _, fl := range l.List {
							for _, nm := range fl.Names {
								params[nm] = true
							}
						}
					}
				}
				return true
			})
			count := map[string]int{}
			typeOf := map[string]string{}
			ast.Inspect(fd, func(n ast.Node) bool {
				id, ok := n.(*ast.Ident)
				if !ok {
					return true
				}
				v, ok := info.Defs[id].(*types.Var)
				if !ok || v.IsField() || id.Name == "_" {
					return true
				}
				kind := "local"
				if params[id] {
					kind = "param"
				}
				base := fn + "." + id.Name
				ty := types.TypeString(v.Type(), q)
				if prev, ok := typeOf[base]; ok && prev != ty {
					count[base]++
					base = fmt.Sprintf("%s#%d", base, count[base]+1)
				}
				typeOf[base] = ty
				out[v] = [2]string{v.Pkg().Path() + "." + base, kind}
				return true
			})
		}
	}
	return out
}

func vars(t *types.Tuple, variadic bool) []Param {
	ps := []Param{}
	for i := 0; i < t.Len(); i++ {
		v := t.At(i)
		ty := types.TypeString(v.Type(), q)
		if variadic && i == t.Len()-1 {
			ty = "..." + types.TypeString(v.Type().(*types.Slice).Elem(), q)
		}
		ps = append(ps, Param{Name: v.Name(), Type: ty})
	}
	return ps
}

func category(p *types.Package) string {
	if p == nil {
		return "builtin"
	}
	if strings.HasPrefix(p.Path(), modPath) {
		return "own"
	}
	return "lib"
}

func declOf(obj types.Object) string {
	if obj.Pkg() == nil || !strings.HasPrefix(obj.Pkg().Path(), modPath) {
		return ""
	}
	rel, _ := filepath.Rel(dir, fset.Position(obj.Pos()).Filename)
	return rel
}

func pkgSym(p *types.Package, local string) (string, *Sym) {
	key := "pkg:" + p.Path()
	cat := "pkg"
	return key, &Sym{Key: key, Name: p.Name(), Pkg: p.Path(), PkgName: p.Name(), Kind: "pkg", Cat: cat,
		Sig: "import \"" + p.Path() + "\"", Params: []Param{}, Results: []Param{}}
}

// fieldOwner finds the struct that declares a field, looking through the named types of its package
// (and structs nested inside them).
func fieldOwner(v *types.Var) string {
	if o, ok := localOwner[v]; ok {
		return o
	}
	p := v.Pkg()
	m, ok := owners[p]
	if !ok {
		m = map[*types.Var]string{}
		var walk func(st *types.Struct, name string)
		walk = func(st *types.Struct, name string) {
			for i := 0; i < st.NumFields(); i++ {
				f := st.Field(i)
				m[f] = name
				tags[f] = st.Tag(i)
				if inner, ok := f.Type().(*types.Struct); ok {
					walk(inner, name+"."+f.Name())
				}
			}
		}
		for _, n := range p.Scope().Names() {
			if tn, ok := p.Scope().Lookup(n).(*types.TypeName); ok {
				if st, ok := tn.Type().Underlying().(*types.Struct); ok {
					walk(st, n)
				}
			}
		}
		// package-level vars of an unnamed struct type, e.g. var known = []struct{...}{...}: known.err
		for _, n := range p.Scope().Names() {
			vr, ok := p.Scope().Lookup(n).(*types.Var)
			if !ok {
				continue
			}
			t := vr.Type()
			for {
				if x, ok := t.(*types.Slice); ok {
					t = x.Elem()
				} else if x, ok := t.(*types.Array); ok {
					t = x.Elem()
				} else if x, ok := t.(*types.Pointer); ok {
					t = x.Elem()
				} else {
					break
				}
			}
			if st, ok := t.(*types.Struct); ok {
				walk(st, n)
			}
		}
		owners[p] = m
	}
	return m[v]
}

func describe(obj types.Object, locals map[*types.Var][2]string) (string, *Sym) {
	pkg := obj.Pkg()
	pkgPath, pkgName := "builtin", "builtin"
	if pkg != nil {
		pkgPath, pkgName = pkg.Path(), pkg.Name()
	}
	s := &Sym{Name: obj.Name(), Pkg: pkgPath, PkgName: pkgName, Cat: category(pkg), Params: []Param{}, Results: []Param{}, Decl: declOf(obj)}
	switch o := obj.(type) {
	case *types.PkgName:
		return pkgSym(o.Imported(), o.Name())
	case *types.Builtin:
		s.Kind = "func"
		s.Key = "builtin." + o.Name()
		return s.Key, s
	case *types.Nil:
		s.Kind = "const"
		s.Key = "builtin.nil"
		s.Sig = "var nil Type"
		return s.Key, s
	case *types.Func:
		o = o.Origin()
		sig := o.Type().(*types.Signature)
		s.Kind = "func"
		head := "func "
		key := pkgPath + "." + o.Name()
		if r := sig.Recv(); r != nil {
			s.Kind = "method"
			rt := r.Type()
			ptr := ""
			if p, ok := rt.(*types.Pointer); ok {
				rt, ptr = p.Elem(), "*"
			}
			rn := types.TypeString(rt, func(*types.Package) string { return "" })
			if i := strings.Index(rn, "["); i >= 0 {
				rn = rn[:i]
			}
			if _, isIface := rt.Underlying().(*types.Interface); isIface {
				ptr = ""
			}
			if n, ok := rt.(*types.Named); ok {
				rn = n.Obj().Name()
			}
			name := r.Name()
			if name == "" || name == "_" {
				head += "(" + ptr + rn + ") "
			} else {
				head += "(" + name + " " + ptr + rn + ") "
			}
			key = pkgPath + "." + rn + "." + o.Name()
			s.Owner = rn
		}
		tp := ""
		if tps := sig.TypeParams(); tps != nil && tps.Len() > 0 {
			var b []string
			for i := 0; i < tps.Len(); i++ {
				b = append(b, tps.At(i).Obj().Name()+" "+types.TypeString(tps.At(i).Constraint(), q))
			}
			tp = "[" + strings.Join(b, ", ") + "]"
		}
		s.Params = vars(sig.Params(), sig.Variadic())
		s.Results = vars(sig.Results(), false)
		s.Sig = head + o.Name() + tp + strings.TrimPrefix(types.TypeString(sig, q), "func")
		s.Key = key
		return key, s
	case *types.TypeName:
		s.Kind = "type"
		key := pkgPath + "." + o.Name()
		u := ""
		if o.IsAlias() {
			u = "= " + types.TypeString(types.Unalias(o.Type()), q)
		} else {
			switch ut := o.Type().Underlying().(type) {
			case *types.Struct:
				u = "struct{ … }"
			case *types.Interface:
				if ut.NumMethods() == 0 {
					u = types.TypeString(ut, q)
				} else if pkg == nil {
					u = "interface{ Error() string }"
				} else {
					u = "interface{ … }"
				}
			case *types.Basic:
				u = ut.Name()
			default:
				u = types.TypeString(ut, q)
			}
		}
		tp := ""
		if n, ok := o.Type().(*types.Named); ok && n.TypeParams() != nil && n.TypeParams().Len() > 0 {
			var b []string
			for i := 0; i < n.TypeParams().Len(); i++ {
				b = append(b, n.TypeParams().At(i).Obj().Name()+" "+types.TypeString(n.TypeParams().At(i).Constraint(), q))
			}
			tp = "[" + strings.Join(b, ", ") + "]"
		}
		s.Sig = "type " + o.Name() + tp + " " + u
		s.Key = key
		return key, s
	case *types.Const:
		s.Kind = "const"
		key := pkgPath + "." + o.Name()
		s.Type = types.TypeString(o.Type(), q)
		if pkg == nil {
			s.Sig = "const " + o.Name() // true, false, iota
		} else {
			s.Sig = "const " + o.Name() + " " + s.Type + " = " + o.Val().ExactString()
		}
		s.Key = key
		return key, s
	case *types.Var:
		s.Type = types.TypeString(o.Type(), q)
		if o.IsField() {
			s.Kind = "field"
			s.Owner = fieldOwner(o)
			s.Tag = tags[o]
			if s.Owner == "" {
				s.Owner = "?"
			}
			s.Key = pkgPath + "." + s.Owner + "." + o.Name()
			s.Sig = s.Owner + "." + o.Name() + " " + s.Type
			if s.Tag != "" {
				s.Sig += " `" + s.Tag + "`"
			}
			return s.Key, s
		}
		if pkg != nil && o.Parent() == pkg.Scope() {
			s.Kind = "var"
			s.Key = pkgPath + "." + o.Name()
			s.Sig = "var " + o.Name() + " " + s.Type
			return s.Key, s
		}
		l, ok := locals[o]
		if !ok {
			return "", nil
		}
		s.Kind, s.Cat = l[1], l[1]
		s.Key = l[0]
		fn := strings.TrimPrefix(l[0], pkgPath+".")
		s.Owner = fn[:strings.LastIndex(fn, ".")]
		s.Sig = "var " + o.Name() + " " + s.Type
		s.Decl = ""
		return s.Key, s
	}
	return "", nil
}
