FROM node:26.13.0-trixie-slim AS deps
RUN npm install --global pnpm@12.16.1 && install -d -o node /app
ENV NEXT_TELEMETRY_DISABLED=1
USER node
WORKDIR /app
COPY --chown=node package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
FROM mcr.microsoft.com/playwright:v1.64.1-noble AS e2e
USER pwuser
WORKDIR /e2e
COPY browser.mjs ./
COPY --from=deps --chown=pwuser:pwuser /app/ ./

FROM deps AS app
COPY --chown=node . .
# Rollen en sjabloon staan naast de modules in de projectmap; compose.yaml geeft die map mee.
COPY --from=duiding --chown=node . /duiding
RUN pnpm exec next build
CMD ["node", "node_modules/next/dist/bin/next", "start", "--port", "3000"]
