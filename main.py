from flask import Flask, render_template, request, session, redirect, url_for, flash
import os
from functools import wraps

# Try to import proxmoxer, but don't fail if it's not installed
try:
    import proxmoxer
    PROXMOXER_AVAILABLE = True
except ImportError:
    PROXMOXER_AVAILABLE = False
    print("Warning: proxmoxer not installed. Install it with: pip install proxmoxer")

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', '#golfski125019')

# Admin credentials - Change these!
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'root')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'jeremy21258')

# Proxmox configuration - Set these in environment variables
PROXMOX_HOST = os.environ.get('PROXMOX_HOST', '10.251.152.130')
PROXMOX_USER = os.environ.get('PROXMOX_USER', 'root@pam')
PROXMOX_PASSWORD = os.environ.get('PROXMOX_PASSWORD', 'jeremy21258')
PROXMOX_VERIFY_SSL = os.environ.get('PROXMOX_VERIFY_SSL', 'False').lower() == 'true'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def get_proxmox_connection():
    """Create and return a Proxmox connection"""
    if not PROXMOXER_AVAILABLE:
        print("Error: proxmoxer module is not installed. Please install it with: pip install proxmoxer")
        return None
    
    try:
        return proxmoxer.ProxmoxAPI(
            PROXMOX_HOST,
            user=PROXMOX_USER,
            password=PROXMOX_PASSWORD,
            verify_ssl=PROXMOX_VERIFY_SSL
        )
    except Exception as e:
        print(f"Error connecting to Proxmox: {e}")
        return None

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/user/<name>')
def user(name):
    # Render the template with the name variable
    return render_template('index.html', name=name)

@app.route('/user/<name>/servers')
def servers(name):
    return render_template('servers.html', name=name)

@app.route('/user/<name>/status')
def status(name):
    return render_template('status.html', name=name)

@app.route('/user/<name>/settings')
def settings(name):
    return render_template('settings.html', name=name)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    # If already logged in, redirect to dashboard
    if 'admin_logged_in' in session:
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Debug output (remove in production)
        print(f"Login attempt - Username: {username}, Expected: {ADMIN_USERNAME}")
        print(f"Password match: {password == ADMIN_PASSWORD}")
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@login_required
def admin_dashboard():
    proxmox = get_proxmox_connection()
    
    if not proxmox:
        return render_template('admin_dashboard.html', 
                             error="Could not connect to Proxmox server. Please check your configuration.",
                             nodes=[],
                             cluster_info=None)
    
    try:
        # Get cluster information
        cluster_info = None
        try:
            cluster_info = proxmox.cluster.status.get()
        except:
            pass
        
        # Get all nodes
        nodes = []
        try:
            node_list = proxmox.nodes.get()
            for node in node_list:
                node_name = node['node']
                
                # Get node status
                node_status = proxmox.nodes(node_name).status.get()
                
                # Get VMs and containers
                vms = []
                try:
                    vms_list = proxmox.nodes(node_name).qemu.get()
                    for vm in vms_list:
                        vm_id = vm['vmid']
                        vm_status = proxmox.nodes(node_name).qemu(vm_id).status.current.get()
                        vms.append({
                            'id': vm_id,
                            'name': vm.get('name', f'VM-{vm_id}'),
                            'status': vm_status.get('status', 'unknown'),
                            'cpu': vm_status.get('cpu', 0),
                            'mem': vm_status.get('mem', 0),
                            'maxmem': vm_status.get('maxmem', 0),
                        })
                except Exception as e:
                    print(f"Error getting VMs for node {node_name}: {e}")
                
                # Get containers
                containers = []
                try:
                    containers_list = proxmox.nodes(node_name).lxc.get()
                    for ct in containers_list:
                        ct_id = ct['vmid']
                        ct_status = proxmox.nodes(node_name).lxc(ct_id).status.current.get()
                        containers.append({
                            'id': ct_id,
                            'name': ct.get('name', f'CT-{ct_id}'),
                            'status': ct_status.get('status', 'unknown'),
                            'cpu': ct_status.get('cpu', 0),
                            'mem': ct_status.get('mem', 0),
                            'maxmem': ct_status.get('maxmem', 0),
                        })
                except Exception as e:
                    print(f"Error getting containers for node {node_name}: {e}")
                
                nodes.append({
                    'name': node_name,
                    'status': node_status.get('status', 'unknown'),
                    'cpu': node_status.get('cpu', 0),
                    'memory_total': node_status.get('memory', {}).get('total', 0),
                    'memory_used': node_status.get('memory', {}).get('used', 0),
                    'memory_free': node_status.get('memory', {}).get('free', 0),
                    'uptime': node_status.get('uptime', 0),
                    'vms': vms,
                    'containers': containers,
                })
        except Exception as e:
            print(f"Error getting nodes: {e}")
            nodes = []
        
        return render_template('admin_dashboard.html', 
                             nodes=nodes, 
                             cluster_info=cluster_info,
                             error=None)
    
    except Exception as e:
        return render_template('admin_dashboard.html', 
                             error=f"Error fetching data: {str(e)}",
                             nodes=[],
                             cluster_info=None)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)