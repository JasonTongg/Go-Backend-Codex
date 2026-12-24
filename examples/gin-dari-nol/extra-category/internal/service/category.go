package service

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"toko/internal/apperror"
	"toko/internal/model"
	"toko/internal/repository"
)

// CategoryService: aturan bisnis kategori. Tidak tahu soal Gin.
type CategoryService struct {
	repo repository.CategoryRepository
}

func NewCategoryService(repo repository.CategoryRepository) *CategoryService {
	return &CategoryService{repo: repo}
}

func (s *CategoryService) List(ctx context.Context) ([]model.Category, error) {
	return s.repo.List(ctx)
}

func (s *CategoryService) Create(ctx context.Context, in model.CategoryInput) (model.Category, error) {
	c := model.Category{Name: strings.TrimSpace(in.Name)}
	if err := s.repo.Create(ctx, &c); err != nil {
		if errors.Is(err, model.ErrCategoryExists) { // sentinel dari repository -> jawaban 409
			return model.Category{}, apperror.New(http.StatusConflict, "category_exists", "category already exists", err)
		}
		return model.Category{}, err
	}
	return c, nil
}
