#!/bin/bash

# ME-CLI Telegram Bot Deployment Script for Ubuntu VPS

set -e

echo "=========================================="
echo "ME-CLI Telegram Bot Deployment"
echo "=========================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}Please run as root (use sudo)${NC}"
    exit 1
fi

# Update system
echo -e "${GREEN}[1/6] Updating system...${NC}"
apt-get update
apt-get upgrade -y

# Install Docker
echo -e "${GREEN}[2/6] Installing Docker...${NC}"
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    systemctl enable docker
    systemctl start docker
    echo -e "${GREEN}Docker installed successfully${NC}"
else
    echo -e "${YELLOW}Docker already installed${NC}"
fi

# Install Docker Compose
echo -e "${GREEN}[3/6] Installing Docker Compose...${NC}"
if ! command -v docker-compose &> /dev/null; then
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    echo -e "${GREEN}Docker Compose installed successfully${NC}"
else
    echo -e "${YELLOW}Docker Compose already installed${NC}"
fi

# Check if .env file exists
echo -e "${GREEN}[4/6] Checking configuration...${NC}"
if [ ! -f .env ]; then
    echo -e "${RED}Error: .env file not found!${NC}"
    echo -e "${YELLOW}Please create .env file from .env.example and fill in the required values${NC}"
    echo -e "${YELLOW}cp .env.example .env${NC}"
    echo -e "${YELLOW}nano .env${NC}"
    exit 1
fi

# Create data directory
echo -e "${GREEN}[5/6] Creating data directory...${NC}"
mkdir -p data
chmod 755 data

# Build and start the bot
echo -e "${GREEN}[6/6] Building and starting the bot...${NC}"
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Check if bot is running
sleep 5
if docker-compose ps | grep -q "Up"; then
    echo -e "${GREEN}=========================================="
    echo -e "Bot deployed successfully!"
    echo -e "==========================================${NC}"
    echo ""
    echo -e "${GREEN}Useful commands:${NC}"
    echo "  View logs:        docker-compose logs -f"
    echo "  Stop bot:         docker-compose stop"
    echo "  Start bot:        docker-compose start"
    echo "  Restart bot:      docker-compose restart"
    echo "  Remove bot:       docker-compose down"
    echo "  View status:      docker-compose ps"
else
    echo -e "${RED}=========================================="
    echo -e "Error: Bot failed to start!"
    echo -e "==========================================${NC}"
    echo "Check logs with: docker-compose logs"
    exit 1
fi