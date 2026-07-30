FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04

ARG ANSIBLE_VERSION=11.2.0
ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        python3-venv \
        python3-dev \
        jq \
        curl \
        ca-certificates \
        git \
        make \
        diffutils \
        unzip \
    && rm -rf /var/lib/apt/lists/*

# Isolated venv keeps system Python clean inside the container.
ENV VIRTUAL_ENV=/opt/ansible
RUN python3 -m venv "${VIRTUAL_ENV}"
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"

RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir \
        "ansible==${ANSIBLE_VERSION}" \
        ansible-lint \
        jmespath \
        deepdiff \
        requests \
        pyyaml

# Install Ansible collections declared by the project when the workspace mounts.
WORKDIR /workspaces/Cloudflare-Backup

COPY ansible/requirements.yml /tmp/requirements.yml
RUN ansible-galaxy collection install -r /tmp/requirements.yml \
    && rm -f /tmp/requirements.yml

CMD ["sleep", "infinity"]
