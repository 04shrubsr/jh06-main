
FROM node:20-alpine AS base
WORKDIR /app
# Copy only package files first to leverage Docker cache
COPY package*.json ./
RUN npm install

#Development with reactive Reloading 
FROM base AS dev
COPY . .
EXPOSE 5173

# The --host 0.0.0.0 is critical for Vite to be accessible outside Docker
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]


#Production Build for handover later---
FROM base AS build
COPY . .
RUN npm run build

#Production Runtime (Nginx)
FROM nginx:alpine AS prod
# Copy only the compiled 'dist' folder from the build stage
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]