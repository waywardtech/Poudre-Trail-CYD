CXX     ?= g++
CXXFLAGS = -std=c++17 -Wall -Wextra -I../include
SRC      = test_engine.cpp ../src/poudre_trail_engine.cpp
BIN      = test_engine

all: $(BIN)

$(BIN): $(SRC)
	$(CXX) $(CXXFLAGS) -o $@ $^

run: $(BIN)
	./$(BIN)

test_prologue: test_prologue.cpp ../src/poudre_trail_engine.cpp
	$(CXX) $(CXXFLAGS) -o $@ $^

prologue: test_prologue
	./test_prologue

test_interlude: test_interlude.cpp ../src/poudre_trail_engine.cpp
	$(CXX) $(CXXFLAGS) -o $@ $^

interlude: test_interlude
	./test_interlude

test_colona: test_colona.cpp ../src/poudre_trail_engine.cpp
	$(CXX) $(CXXFLAGS) -o $@ $^

colona: test_colona
	./test_colona

test_road: test_road.cpp ../src/poudre_trail_engine.cpp
	$(CXX) $(CXXFLAGS) -o $@ $^

road: test_road
	./test_road

test_high_water: test_high_water.cpp ../src/poudre_trail_engine.cpp
	$(CXX) $(CXXFLAGS) -o $@ $^

high_water: test_high_water
	./test_high_water

test_postlog: test_postlog.cpp ../src/poudre_trail_engine.cpp
	$(CXX) $(CXXFLAGS) -o $@ $^

postlog: test_postlog
	./test_postlog

clean:
	rm -f $(BIN) test_prologue test_interlude test_colona test_road test_high_water test_postlog
