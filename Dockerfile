FROM ghcr.io/oras-project/oras:v1.5.0@sha256:c5ae490bc6a3a095a6400107134433414bce6bf7f95610eaff1b82d8c935d4d4 AS plugins

# Marmot downloads all 71 core plugins at start. This image holds only the ones we use and starts with that turned off.
# Plugins are pinned by digest; the registry stores each binary gzipped.
WORKDIR /plugins
RUN oras pull --platform linux/arm64 ghcr.io/marmotdata/plugins/postgresql@sha256:0836db48db04c461382592843a873141d996bf5fce90269fc6e0d757b7a504d2 \
    && oras pull --platform linux/arm64 ghcr.io/marmotdata/plugins/dbt@sha256:256fc695328076910f149c2df0873359b463a7709dae960a0cba20e308197035 \
    && for f in marmot-plugin-*; do gunzip -c "$f" > "$f.bin" && mv "$f.bin" "$f" && chmod 755 "$f"; done

# Marmot is built from the upstream release source plus patches/ (the Dagu, dlt and Lambda providers) and marmot-ui/
# (their logos). Keep the commit, the version and the final base image on the same release.
FROM node:22-alpine@sha256:83d923b3c7447fd998cbada9d918d67f64efc7375a104f4ce681f0e8cd496400 AS source
RUN apk add --no-cache git
ADD https://github.com/marmotdata/marmot.git#75ec0003ab860b8ddb6497e8f59fc9de7c36a316 /src
COPY patches/ /patches/
RUN cd /src && git init -q && git apply --verbose /patches/*.patch
COPY marmot-ui/tool-logos/ /src/web/marmot/src/lib/mm/tool-logos/

FROM node:22-alpine@sha256:83d923b3c7447fd998cbada9d918d67f64efc7375a104f4ce681f0e8cd496400 AS frontend
RUN corepack enable && corepack prepare pnpm@11 --activate
COPY --from=source /src/web/marmot /app/web/marmot
WORKDIR /app/web/marmot
RUN pnpm install --frozen-lockfile && node scripts/generate-icon-bundle.mjs && pnpm build

FROM golang:1.27@sha256:3e9fdd830830e9c6005d172aefd8a14aa1fd193c9975c6cb244b7810173f6d1a AS binary
COPY --from=source /src /app
COPY --from=frontend /app/web/marmot/build /app/internal/staticfiles/build
WORKDIR /app
RUN CGO_ENABLED=0 go build -tags production \
    -ldflags '-s -w -X github.com/marmotdata/marmot/internal/cmd.Version=0.14.0' -o /marmot ./cmd/main.go

FROM ghcr.io/marmotdata/marmot:0.14.0-distroless@sha256:e42382dd440c290f6110894c2997cd7dba992a66e5e9796fa89696861d061bce

COPY --from=binary /marmot /usr/local/bin/marmot
COPY --from=plugins /plugins /plugins
ENV MARMOT_PLUGINS_DIR=/plugins \
    MARMOT_PLUGINS_AUTOINSTALL=false
