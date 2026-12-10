FROM node:14-alpine@sha256:434215b487a329c9e867202ff89e704d3a75e554822e07f3e0c0f9e606121b33
WORKDIR /site
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY dist ./dist
USER node
CMD ["node", "-e", "require('http').createServer((q,s)=>s.end(require('fs').readFileSync('dist/app.js'))).listen(8080)"]
