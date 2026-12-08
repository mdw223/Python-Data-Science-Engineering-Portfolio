# nodeapp

# Base image: Node.js 18 on Alpine (small Linux distro)
FROM node:18-alpine
# Set the working directory inside the container
WORKDIR /app
# Copy application files into the image
COPY getting-started-todo-app/ .
# Install production-only dependencies with Yarn (a node.js package manager)
RUN yarn install --production
# Default command: start the Node app
CMD ["node", "src/index.js"]
# Document that the app listens on port 3000
EXPOSE 3000