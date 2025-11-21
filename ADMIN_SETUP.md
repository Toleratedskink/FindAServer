# Admin Dashboard Setup Guide

This guide will help you set up the admin dashboard with Proxmox integration.

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

### Option 1: Environment Variables (Recommended)

Create a `.env` file in the project root (or set environment variables):

```bash
# Flask Secret Key (generate a random string)
SECRET_KEY=#golfski125019

# Admin Credentials (CHANGE THESE!)
ADMIN_USERNAME=root
ADMIN_PASSWORD=jeremy21258

# Proxmox Configuration
PROXMOX_HOST=10.251.152.130  # Your Proxmox server IP or hostname
PROXMOX_USER=root@pam       # Your Proxmox username
PROXMOX_PASSWORD=jeremy21258
PROXMOX_VERIFY_SSL=False    # Set to True if using SSL certificates
```

### Option 2: Edit main.py Directly

You can also edit the default values in `main.py`:

```python
ADMIN_USERNAME = 'root'
ADMIN_PASSWORD = 'jeremy21258'
PROXMOX_HOST = '10.251.152.130'
PROXMOX_USER = 'root@pam'
PROXMOX_PASSWORD = 'jeremy21258'
PROXMOX_VERIFY_SSL = False
```

## Accessing the Admin Dashboard

1. Start the Flask server:
```bash
python main.py
```

2. Navigate to: `http://localhost:5000/admin/login`

3. Login with your admin credentials

4. You'll see the admin dashboard with:
   - All Proxmox nodes
   - CPU usage for each node
   - Memory usage (used/total)
   - Uptime information
   - List of all VMs with their status, CPU, and memory
   - List of all containers with their status, CPU, and memory

## Security Notes

⚠️ **IMPORTANT**: 
- Change the default admin username and password!
- Use a strong SECRET_KEY for production
- Consider using environment variables instead of hardcoding credentials
- For production, use HTTPS and proper SSL certificates

## Troubleshooting

### "Could not connect to Proxmox server"
- Check that PROXMOX_HOST is correct (IP address or hostname)
- Verify PROXMOX_USER and PROXMOX_PASSWORD are correct
- Ensure your Proxmox server is accessible from this machine
- Check firewall settings

### SSL Certificate Errors
- Set PROXMOX_VERIFY_SSL=False if using self-signed certificates
- Or install proper SSL certificates on your Proxmox server

### No Nodes/VMs Showing
- Verify your Proxmox user has proper permissions
- Check that VMs and containers exist on your Proxmox server
- Review the error messages in the dashboard

