from flask import Flask, request, jsonify, send_from_directory
import numpy as np
import json
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

app = Flask(__name__, static_folder='static')

def generate_data(distribution):
    n = np.random.randint(100, 1001)
    noise_scale = 0.05

    if distribution == 'normal':
        mu = np.random.uniform(-3, 3)
        sigma = np.random.uniform(0.5, 2.5)
        data = np.random.normal(mu, sigma, n)
        noise = np.random.normal(0, noise_scale * sigma, n)
        data = data + noise

    elif distribution == 'uniform':
        a = np.random.uniform(-5, 0)
        b = a + np.random.uniform(2, 8)
        data = np.random.uniform(a, b, n)
        noise = np.random.normal(0, noise_scale * (b - a), n)
        data = data + noise

    elif distribution == 'bimodal':
        mu1 = np.random.uniform(-4, -1)
        mu2 = np.random.uniform(1, 4)
        sigma = np.random.uniform(0.4, 1.2)
        n1 = int(n * np.random.uniform(0.3, 0.7))
        n2 = n - n1
        data = np.concatenate([
            np.random.normal(mu1, sigma, n1),
            np.random.normal(mu2, sigma, n2)
        ])
        noise = np.random.normal(0, noise_scale * sigma, n)
        data = data + noise

    elif distribution == 'poisson':
        lam = np.random.uniform(2, 15)
        data = np.random.poisson(lam, n).astype(float)
        noise = np.random.normal(0, noise_scale * np.sqrt(lam), n)
        data = data + noise

    elif distribution == 'exponential':
        scale = np.random.uniform(0.5, 3.0)
        data = np.random.exponential(scale, n)
        noise = np.random.normal(0, noise_scale * scale, n)
        data = np.abs(data + noise)

    return data.tolist()

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

def compute_swarm_positions(data, dot_size=5, canvas_width=600, canvas_height=160):
    """
    Use seaborn/matplotlib to compute true non-overlapping beeswarm positions.
    Returns list of {x, y} in data/normalised coordinates.
    """
    arr = np.array(data)
    fig, ax = plt.subplots(figsize=(canvas_width / 100, canvas_height / 100), dpi=100)
    col = sns.swarmplot(x=arr, ax=ax, size=dot_size, color='steelblue', orient='h',
                        warn_thresh=1.0)
    pts = []
    for coll in ax.collections:
        offsets = coll.get_offsets()
        if len(offsets) > 0:
            pts.extend(offsets.tolist())
    plt.close(fig)
    if not pts:
        pts = [[v, 0.0] for v in data]
    return [{'x': float(p[0]), 'y': float(p[1])} for p in pts]

@app.route('/generate', methods=['POST'])
def generate():
    body = request.get_json()
    distribution = body.get('distribution', 'normal')
    data = generate_data(distribution)
    swarm = compute_swarm_positions(data)
    return jsonify({'data': data, 'swarm': swarm, 'n': len(data)})

@app.route('/estimate', methods=['POST'])
def estimate():
    body = request.get_json()
    data = np.array(body.get('data', []))
    bin_size = float(body.get('bin_size', 1.0))

    if len(data) == 0 or bin_size <= 0:
        return jsonify({'error': 'Invalid input'}), 400

    data_min = float(np.min(data))
    data_max = float(np.max(data))

    bin_start = np.floor(data_min / bin_size) * bin_size
    bin_end = np.ceil(data_max / bin_size) * bin_size + bin_size
    edges = np.arange(bin_start, bin_end, bin_size)

    counts, bin_edges = np.histogram(data, bins=edges)
    density = counts / (len(data) * bin_size)

    bin_centers = ((bin_edges[:-1] + bin_edges[1:]) / 2).tolist()

    return jsonify({
        'bin_centers': bin_centers,
        'density': density.tolist(),
        'bin_edges': bin_edges.tolist(),
        'bin_size': bin_size,
        'n': len(data)
    })

if __name__ == '__main__':
    os.makedirs('static', exist_ok=True)
    app.run(debug=True, port=5000)