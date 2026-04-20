#!/bin/bash

# This script installs the necessary Python packages for the smart humanoid robot project.

# Update package list and install pip if not installed
sudo apt-get update
sudo apt-get install -y python3-pip

# Install required Python packages
pip3 install -r requirements.txt