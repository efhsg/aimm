FROM node:26.13.0-trixie-slim
RUN npm install --global pnpm@12.16.1 && install -d -o node /app
ENV NEXT_TELEMETRY_DISABLED=1
USER node
WORKDIR /app
COPY --chown=node package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY --chown=node . .
RUN pnpm exec next build
CMD ["node", "node_modules/next/dist/bin/next", "start", "--port", "3000"]
