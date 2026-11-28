#!/bin/bash
set -Eeuo pipefail

# ============================================================================
# Vice OS Firewall Setup Script
# Configures UFW for secure desktop usage (IPv4 & IPv6) persistently.
# ============================================================================

WORKDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$WORKDIR/lib/common.sh"
install_cleanup

LOCKFILE="/var/lock/vice-firewall.lock"
LOCK_HELD=0

# --- Cleanup Function ---
cleanup() {
    local exit_code=$?
    if [ "$LOCK_HELD" -eq 1 ] && [ -f "$LOCKFILE" ]; then
        rm -f "$LOCKFILE"
    fi
    if [ $exit_code -eq 0 ]; then
        log_success "Firewall configuration script completed."
    else
        log_error "Firewall configuration failed with exit code $exit_code."
    fi
    exit $exit_code
}

trap cleanup EXIT SIGINT SIGTERM

# Restore baseline user.rules/user6.rules when stripped by 99_cleanup.sh for first boot
ensure_ufw_user_rules() {
    local rule_file
    for rule_file in user.rules user6.rules; do
        local dest="/etc/ufw/$rule_file"
        if [ ! -f "$dest" ]; then
            local template=""
            if [ -f "/usr/share/ufw/iptables/$rule_file" ]; then
                template="/usr/share/ufw/iptables/$rule_file"
            elif [ -f "/usr/share/ufw/$rule_file" ]; then
                template="/usr/share/ufw/$rule_file"
            else
                log_error "Missing UFW rule template for $rule_file in /usr/share/ufw/iptables or /usr/share/ufw."
                exit 1
            fi

            log_info "Restoring missing $dest from $template..."
            mkdir -p /etc/ufw
            cp "$template" "$dest"
            chown root:root "$dest"
            chmod 640 "$dest"
        fi
    done
}

# --- Main ---
show_help() {
    cat <<HELP
GTA VI OS Firewall Setup Utility

Usage: $0
Options:
  help, --help, -h   Show this help message
HELP
}

main() {
    if [ "${1:-}" = "help" ] || [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
        show_help
        exit 0
    fi

    check_root
    check_dependencies "ufw"

    # Prevent concurrent execution
    exec 9>"$LOCKFILE"
    if ! flock -n 9; then
        log_warn "Another firewall configuration process is already running. Exiting."
        exit 0
    fi
    LOCK_HELD=1

    log_warn "Configuring Vice OS Firewall (This will RESET existing rules)..."

    # 0. Ensure user.rules/user6.rules exist before resetting (99_cleanup.sh strips them for first-boot trigger)
    ensure_ufw_user_rules

    # 1. Reset UFW to ensure a clean slate (idempotency)
    log_info "Resetting UFW rules..."
    if ! ufw --force reset >/dev/null; then
        log_error "Failed to reset UFW rules."
        exit 1
    fi

    # 2. Ensure IPv6 is enabled in UFW config (handled declaratively by /etc/default/ufw on build,
    # but we enforce it here for runtime safety)
    if [ -f /etc/default/ufw ] && ! grep -q "^IPV6=yes" /etc/default/ufw; then
        log_info "Enabling IPv6 in UFW..."
        sed -i 's/^IPV6=no/IPV6=yes/' /etc/default/ufw
    fi

    # 3. Set default policies
    if ! ufw default deny incoming >/dev/null; then
        log_error "Failed to set UFW default incoming deny policy."
        exit 1
    fi
    if ! ufw default allow outgoing >/dev/null; then
        log_error "Failed to set UFW default outgoing allow policy."
        exit 1
    fi

    # 4. Explicitly allow loopback traffic (Critical for desktop IPC)
    if ! ufw allow in on lo >/dev/null || ! ufw allow out on lo >/dev/null; then
        log_error "Failed to allow loopback traffic in UFW."
        exit 1
    fi

    # 5. Persistently drop invalid packets for both IPv4 and IPv6
    log_info "Adding persistent invalid packet dropping rules..."

    local rule4="-A ufw-before-input -m conntrack --ctstate INVALID -j DROP"
    local rule6="-A ufw6-before-input -m conntrack --ctstate INVALID -j DROP"

    if [ -f /etc/ufw/before.rules ] && ! grep -qF -- "$rule4" /etc/ufw/before.rules; then
        sed -i "/# End required lines/a $rule4" /etc/ufw/before.rules
    fi
    if [ -f /etc/ufw/before6.rules ] && ! grep -qF -- "$rule6" /etc/ufw/before6.rules; then
        sed -i "/# End required lines/a $rule6" /etc/ufw/before6.rules
    fi

    # 6. Allow essential services
    log_info "Allowing SSH (port 22)..."
    if ! ufw limit 22/tcp >/dev/null; then
        log_error "Failed to configure SSH rate-limit rule (22/tcp)."
        exit 1
    fi

    log_info "Allowing NTP (port 123)..."
    ufw allow 123/udp >/dev/null || log_warn "Could not add UFW rule for NTP (123/udp)."

    log_info "Allowing mDNS (port 5353)..."
    ufw allow 5353/udp >/dev/null || log_warn "Could not add UFW rule for mDNS (5353/udp)."

    log_info "Allowing Samba (ports 137, 138, 139, 445)..."
    ufw allow 137:139/udp >/dev/null || log_warn "Could not add UFW rule for Samba NetBIOS UDP (137:139/udp)."
    ufw allow 137:139/tcp >/dev/null || log_warn "Could not add UFW rule for Samba NetBIOS TCP (137:139/tcp)."
    ufw allow 445/tcp >/dev/null || log_warn "Could not add UFW rule for Samba SMB (445/tcp)."

    # 7. Enable the firewall (this compiles and loads the ruleset, including the before.rules changes)
    log_info "Enabling UFW..."
    if ! ufw --force enable >/dev/null; then
        log_error "Failed to enable UFW firewall."
        exit 1
    fi

    log_success "Firewall configured and enabled successfully."
    log_warn "NOTE: If you install Docker later, it bypasses UFW by default. Configure Docker's iptables setting if strict firewalling is required."
}

main "$@"
