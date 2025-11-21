# Network Setup for Ubuntu VM on Proxmox

## Step 1: Check Your VM's IP Address

Run this on your Ubuntu VM:
```bash
ip addr show
# or
hostname -I
```

You should see an IP address like `10.251.152.xxx` (on your network).

## Step 2: Check if Flask is Running and Listening

On your Ubuntu VM, check if the app is listening on all interfaces:
```bash
sudo netstat -tlnp | grep 5000
# or
sudo ss -tlnp | grep 5000
```

You should see something like:
```
0.0.0.0:5000    LISTEN
```

If you see `127.0.0.1:5000` instead, the app is only listening on localhost.

## Step 3: Configure Ubuntu Firewall (UFW)

Ubuntu's firewall might be blocking port 5000. Run these commands on your Ubuntu VM:

```bash
# Check firewall status
sudo ufw status

# Allow port 5000
sudo ufw allow 5000/tcp

# If you want to allow from specific network only:
# sudo ufw allow from 10.251.152.0/24 to any port 5000

# Enable firewall if not already enabled
sudo ufw enable
```

## Step 4: Verify Proxmox Network Configuration

Make sure your Ubuntu VM has:
1. A network interface configured (bridge or NAT)
2. An IP address on your network
3. The VM can reach other machines on your network

## Step 5: Test the Connection

From another machine on your network:
```bash
# Replace with your VM's IP address
curl http://10.251.152.XXX:5000
```

Or open in a browser:
```
http://10.251.152.XXX:5000
```

## Troubleshooting

### If you still can't access it:

1. **Check if the app is actually running:**
   ```bash
   ps aux | grep python
   ```

2. **Check firewall rules:**
   ```bash
   sudo ufw status numbered
   ```

3. **Test locally on the VM first:**
   ```bash
   curl http://localhost:5000
   # or
   curl http://127.0.0.1:5000
   ```

4. **Check if something else is using port 5000:**
   ```bash
   sudo lsof -i :5000
   ```

5. **Try a different port** (if 5000 is blocked):
   - Change `port=5000` to `port=8080` in main.py
   - Then: `sudo ufw allow 8080/tcp`

6. **Check Proxmox firewall** (if enabled):
   - Log into Proxmox web interface
   - Check Datacenter → Firewall
   - Make sure rules allow traffic to your VM

## Quick Start Commands

Run these on your Ubuntu VM:

```bash
# 1. Navigate to your app directory
cd /path/to/FindAServer

# 2. Activate virtual environment
source venv/bin/activate

# 3. Allow firewall port
sudo ufw allow 5000/tcp

# 4. Start the app
python main.py
```

The app should now be accessible from your network at:
`http://YOUR_VM_IP:5000`

