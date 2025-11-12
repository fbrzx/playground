# Multi-stage build for React/Vite Frontend
FROM node:20-alpine as base

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy application code
COPY . .

# Expose port
EXPOSE 5173

# Development command (will be overridden in docker-compose)
CMD ["npm", "run", "dev", "--", "--host"]
