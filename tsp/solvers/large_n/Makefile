CXX ?= g++
CXXFLAGS ?= -O3 -march=native -std=c++17 -DNDEBUG -Wall -Wextra
BIN := bin/large_n
SRC := src/large_n.cpp

all: $(BIN)

$(BIN): $(SRC)
	@mkdir -p bin
	$(CXX) $(CXXFLAGS) -o $@ $<

clean:
	rm -f $(BIN)

.PHONY: all clean
