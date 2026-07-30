.PHONY: help setup backup compare restore list-backups lint syntax check-compare-unit

ANSIBLE_DIR := ansible
export ANSIBLE_CONFIG := $(ANSIBLE_DIR)/ansible.cfg

help:
	@echo "Cloudflare Backup targets:"
	@echo "  make setup            Install Ansible collections"
	@echo "  make backup           Snapshot Cloudflare config -> backups/<timestamp>"
	@echo "  make list-backups     List local backup runs"
	@echo "  make compare          Diff two backup runs (CF_COMPARE_BASELINE / CF_COMPARE_CANDIDATE)"
	@echo "  make restore          Dry-run restore (CF_RESTORE_ZONE, optional CF_RESTORE_RUN)"
	@echo "  make syntax           ansible-playbook --syntax-check all playbooks"
	@echo "  make lint             ansible-lint (if available)"
	@echo "  make check-compare-unit  Run offline compare script self-check"

setup:
	ansible-galaxy collection install -r $(ANSIBLE_DIR)/requirements.yml
	chmod +x scripts/*.sh ansible/roles/cloudflare_compare/files/compare_backups.py

backup:
	./scripts/backup.sh

list-backups:
	cd $(ANSIBLE_DIR) && ansible-playbook playbooks/list-backups.yml

compare:
	./scripts/compare.sh

restore:
	./scripts/restore.sh

syntax:
	cd $(ANSIBLE_DIR) && ansible-playbook --syntax-check playbooks/backup.yml
	cd $(ANSIBLE_DIR) && ansible-playbook --syntax-check playbooks/compare.yml
	cd $(ANSIBLE_DIR) && ansible-playbook --syntax-check playbooks/restore.yml
	cd $(ANSIBLE_DIR) && ansible-playbook --syntax-check playbooks/list-backups.yml

lint:
	@command -v ansible-lint >/dev/null || { echo "ansible-lint not installed"; exit 1; }
	ansible-lint $(ANSIBLE_DIR)/playbooks $(ANSIBLE_DIR)/roles

check-compare-unit:
	./scripts/selfcheck-compare.sh
