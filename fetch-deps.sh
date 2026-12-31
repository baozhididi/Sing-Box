#!/bin/bash
# Fetch official sing-box release binaries for the x86 and arm build baselines.
# Usage: bash fetch-deps.sh   (default version: 1.14.11; override with SING_BOX_VERSION)
# Optional proxy fallback: SING_BOX_DL_PROXY (e.g. 127.0.0.1:2334)
set -eu
cd "$(dirname "$0")"
SB_VERSION="${SING_BOX_VERSION:-1.14.11}"

docker_gw() {
    command -v ip >/dev/null 2>&1 || return 1
    ip -4 addr show docker0 2>/dev/null | awk '/inet /{print $2}' | cut -d/ -f1
}

fetch() (
    arch="$1"
    out="$2"
    dest="${out}/app/bin"
    if [ -x "${dest}/sing-box" ] && [ -s "${dest}/libcronet.so" ]; then
        echo "[跳过] ${dest} 已有内核"
        return 0
    fi
    url="https://github.com/SagerNet/sing-box/releases/download/v${SB_VERSION}/sing-box-${SB_VERSION}-linux-${arch}.tar.gz"
    echo "[拉取] sing-box v${SB_VERSION} linux-${arch}"
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT
    curl -fsSL --retry 3 --retry-delay 2 --connect-timeout 15 -o "${tmp}/core.tgz" "$url" \
        || https_proxy="${SING_BOX_DL_PROXY:-$(docker_gw 2>/dev/null || echo):2334}" \
           curl -fsSL --retry 3 --retry-delay 2 --connect-timeout 15 -o "${tmp}/core.tgz" "$url" \
        || { echo "[失败] 下载 $url（可设 SING_BOX_DL_PROXY 后重试）"; exit 1; }
    tar -xzf "${tmp}/core.tgz" -C "$tmp"
    srcdir="${tmp}/sing-box-${SB_VERSION}-linux-${arch}"
    for f in sing-box libcronet.so LICENSE; do
        [ -s "${srcdir}/$f" ] || { echo "[失败] 发行包缺少 $f"; exit 1; }
    done
    mkdir -p "$dest"
    cp "${srcdir}/sing-box" "${srcdir}/libcronet.so" "${srcdir}/LICENSE" "$dest/"
    chmod +x "${dest}/sing-box"
    echo "[完成] ${dest}"
)

fetch amd64 x86
fetch arm64 arm

for a in x86 arm; do
    if [ ! -f "${a}/app/dashboard/index.html" ]; then
        echo "[缺失] ${a}/app/dashboard（官方面板构建产物，随仓库入库）"
        exit 1
    fi
done

echo "依赖就绪，可直接打包: fnpack build"
