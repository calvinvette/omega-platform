#!/usr/bin/env bash

# Pull the main package
git pull

# Pull each submodule
for i in omega-*; 
do 
	cd "$i" 
	git pull
	cd ..
done
