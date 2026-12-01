# blocklns — exact block large-neighbourhood search (route R2).
# Single-threaded C++17, -O3.
CXX      ?= g++
CXXFLAGS ?= -O3 -std=c++17 -march=native -funroll-loops -DNDEBUG -Wall -Wextra
SRC      := blocklns.cpp
BIN      := bin/blocklns

all: $(BIN)

$(BIN): $(SRC)
	@mkdir -p bin
	$(CXX) $(CXXFLAGS) -o $@ $<

selftest: $(BIN)
	./$(BIN) --selftest

clean:
	rm -rf bin

.PHONY: all selftest clean
