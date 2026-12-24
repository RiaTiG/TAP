#!/bin/bash
set -euo pipefail
if [ "$(id -u)" -ne 0 ]; then
    echo "Запустите: sudo bash install.sh" >&2
    exit 1
fi

install -d -m 755 /var/cache/pinsky-lab6
cd /var/cache/pinsky-lab6
curl --fail --location --retry 3 'https://github.com/k3s-io/k3s/releases/download/v1.37.4%2Bk3s1/k3s' -o k3s
curl --fail --location --retry 3 'https://github.com/derailed/k9s/releases/download/v0.60.0/k9s_Linux_amd64.tar.gz' -o k9s_Linux_amd64.tar.gz
curl --fail --location --retry 3 'https://raw.githubusercontent.com/k3s-io/k3s/v1.37.4%2Bk3s1/install.sh' -o install-k3s.sh
printf '%s  %s\n' 'ad6b0a993104a25431e33689048daa021c446e0dbe084da22ab3efe4cea65107' k3s '5a85507b091a02d5891c90c2265d94f3ceb87b37bd9104f463fb919e7d71c53d' k9s_Linux_amd64.tar.gz 'ed01f89fd977bf20ac1516bbebf8370bf3ddbaa55dac8aba610956a4c78cc00b' install-k3s.sh | sha256sum --check
install -m 755 k3s /usr/local/bin/k3s
tar -xzf k9s_Linux_amd64.tar.gz k9s
install -m 755 k9s /usr/local/bin/k9s

install -d -m 755 /var/lib/rancher/k3s/agent/etc/kubelet.conf.d
cat > /var/lib/rancher/k3s/agent/etc/kubelet.conf.d/10-pinsky-swap.conf <<'YAML'
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
failSwapOn: false
memorySwap:
  swapBehavior: NoSwap
YAML
INSTALL_K3S_VERSION='v1.37.4+k3s1' INSTALL_K3S_SKIP_DOWNLOAD=true INSTALL_K3S_EXEC='server --node-name pinsky-node --disable traefik --disable servicelb --disable metrics-server --disable local-storage --write-kubeconfig-mode 600' sh ./install-k3s.sh
k3s kubectl wait --for=create node/pinsky-node --timeout=180s
k3s kubectl wait --for=condition=Ready node/pinsky-node --timeout=180s
