FROM node:22-alpine
RUN apk add --no-cache ffmpeg
WORKDIR /app
COPY server.js ./server.js
ENV NODE_ENV=production API_PORT=3000
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD node -e "fetch('http://127.0.0.1:3000/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "server.js"]
