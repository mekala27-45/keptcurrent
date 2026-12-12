# answer IMG-03: Node.js 14 ended 2023-04-30. Node.js 24 is supported to 2028-04-30.
FROM node:24-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4
WORKDIR /site
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY dist ./dist
USER node
CMD ["node", "-e", "require('http').createServer((q,s)=>s.end(require('fs').readFileSync('dist/app.js'))).listen(8080)"]
