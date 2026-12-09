Geo stores named locations (longitude, latitude), and can then calculate distances and find locations within a given radius.

**Used for:** "nearest store or driver" features.

```go
// store locations
client.GeoAdd(ctx, "sellers", &redis.GeoLocation{
	Name:      "Toko A",
	Longitude: 106.822702,
	Latitude:  -6.177590,
})
client.GeoAdd(ctx, "sellers", &redis.GeoLocation{
	Name:      "Toko B",
	Longitude: 106.820889,
	Latitude:  -6.174964,
})

// distance between two locations
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "km").Val() // 0.3543

// find all locations within 5 km of a point
sellers := client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Longitude:  106.821825,
	Latitude:   -6.175105,
	Radius:     5,
	RadiusUnit: "km",
}).Val() // [Toko A Toko B]
```

The order of `GeoSearch` results is not guaranteed. Add `Sort: "ASC"` to sort them from nearest. Distance units: `"m"`, `"km"`, `"mi"`, `"ft"`.

## Other Geo methods

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `GeoAdd(ctx, key, &GeoLocation...)` | store one or many locations | `int64` number of **new** locations |
| `GeoPos(ctx, key, name...)` | read a location's coordinates | `[]*redis.GeoPos` (`nil` if missing) |
| `GeoDist(ctx, key, a, b, unit)` | distance between two locations | `float64` |
| `GeoSearch(ctx, key, &GeoSearchQuery)` | find location names in a radius or box | `[]string` |
| `GeoSearchLocation(ctx, key, &GeoSearchLocationQuery)` | the same, plus distance and coordinates | `[]redis.GeoLocation` |
| `GeoHash(ctx, key, name...)` | geohash code for each location | `[]string` |
| `ZRem(ctx, key, name...)` | delete locations | `int64` |

```go
// many locations at once
client.GeoAdd(ctx, "sellers",
	&redis.GeoLocation{Name: "Toko A", Longitude: 106.822702, Latitude: -6.177590},
	&redis.GeoLocation{Name: "Toko B", Longitude: 106.820889, Latitude: -6.174964},
	&redis.GeoLocation{Name: "Toko C", Longitude: 106.823039, Latitude: -6.194935},
).Val() // 3 (run it again: 0, they already exist)

pos := client.GeoPos(ctx, "sellers", "Toko A").Val()[0]
// pos.Longitude = 106.82269960641861, pos.Latitude = -6.1775907255264
// slightly different from the input because Redis stores it as a geohash

client.GeoPos(ctx, "sellers", "Toko X").Val() // [<nil>], location does not exist

// GeoDist: distance between two locations in km
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "km").Val() // 0.3543

// GeoSearch: location names within 5 km of Toko A
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Member: "Toko A", Radius: 5, RadiusUnit: "km", Sort: "ASC",
}).Val() // [Toko A Toko B Toko C]

// GeoSearchLocation: the same, plus each result's distance
locs := client.GeoSearchLocation(ctx, "sellers", &redis.GeoSearchLocationQuery{
	GeoSearchQuery: redis.GeoSearchQuery{
		Member: "Toko A", Radius: 5, RadiusUnit: "km", Sort: "ASC",
	},
	WithDist: true, // fill the Dist field
}).Val()
fmt.Println(locs[1].Name, locs[1].Dist) // Toko B 0.3543

// ZRem: delete a location (Geo is stored as a Sorted Set)
client.GeoAdd(ctx, "sellers", &redis.GeoLocation{Name: "Toko Tutup", Longitude: 106.83, Latitude: -6.18})
client.ZRem(ctx, "sellers", "Toko Tutup").Val() // 1, location deleted
```

## GeoDist distance units

The last `GeoDist` parameter is the unit. If left empty (`""`), go-redis uses `"km"`.

```go
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "m").Val()  // 354.274
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "km").Val() // 0.3543
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "mi").Val() // 0.2201
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "ft").Val() // 1162.3162
```

If either location does not exist, the result is `0` with the error `redis.Nil`.

## GeoSearchQuery fields

| Field | What it holds |
| --- | --- |
| `Longitude`, `Latitude` | the centre point, from coordinates |
| `Member` | the centre point, from a stored location (instead of coordinates) |
| `Radius`, `RadiusUnit` | search inside a circle |
| `BoxWidth`, `BoxHeight`, `BoxUnit` | search inside a box (instead of a radius) |
| `Sort` | `"ASC"` nearest first, `"DESC"` farthest first |
| `Count` | limit the number of results |

Pick **one** centre point (coordinates or `Member`) and **one** area shape (radius or box).

```go
// from coordinates, 1 km radius, nearest first
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Longitude: 106.821825, Latitude: -6.175105,
	Radius: 1, RadiusUnit: "km",
	Sort: "ASC",
}).Val() // [Toko B Toko A]

// from Toko A's location, 5 km radius, at most 2 results
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Member: "Toko A",
	Radius: 5, RadiusUnit: "km",
	Sort: "ASC", Count: 2,
}).Val() // [Toko A Toko B]  (Toko A itself is included)

// a 2 km x 6 km box centred on Toko B
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Member: "Toko B",
	BoxWidth: 2, BoxHeight: 6, BoxUnit: "km",
	Sort: "ASC",
}).Val() // [Toko B Toko A Toko C]
```

## Distance per result: GeoSearchLocation

`GeoSearch` only returns names. If you need the distance or coordinates (for example to show "300 m from you"), use `GeoSearchLocation`:

```go
locations := client.GeoSearchLocation(ctx, "sellers", &redis.GeoSearchLocationQuery{
	GeoSearchQuery: redis.GeoSearchQuery{
		Longitude: 106.821825, Latitude: -6.175105,
		Radius: 5, RadiusUnit: "km",
		Sort: "ASC",
	},
	WithDist:  true, // fills the Dist field
	WithCoord: true, // fills Longitude and Latitude
}).Val()

for _, loc := range locations {
	fmt.Printf("%s %.4f km\n", loc.Name, loc.Dist)
}
// Toko B 0.1050 km
// Toko A 0.2929 km
// Toko C 2.2098 km
```

`Dist` uses the same unit as `RadiusUnit` (or `BoxUnit`).

## GeoHash and deleting locations

`GeoHash` returns a text code for a location. Nearby locations share the same code prefix.

Geo is stored as a Sorted Set, so there is no `GeoDel`. Delete and count locations with Sorted Set commands:

```go
client.GeoHash(ctx, "sellers", "Toko A", "Toko B").Val() // [qqguyg3uvm0 qqguygbs5p0]

client.Type(ctx, "sellers").Val()            // "zset"
client.ZRem(ctx, "sellers", "Toko C").Val()  // 1, Toko C deleted
client.ZCard(ctx, "sellers").Val()           // 2 locations left
```

`GeoRadius` and `GeoRadiusByMember` have been **deprecated** since Redis 6.2. Use `GeoSearch`.
