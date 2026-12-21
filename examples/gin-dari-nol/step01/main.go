package main

import (
	"encoding/json"
	"log"
	"net/http"
)

func main() {
	// "GET /ping": method dan path sekaligus (Go 1.22 ke atas)
	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
	})

	log.Println("listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
