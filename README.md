# Histogram Density Estimator
This is an interactive demo of histogram nonparametric density estimation made for STAT 391.
## How to Run
1. Download all files, keeping the following structure:
```
project/
├── app.py              # Flask backend
├── requirements.txt    # Python dependencies
└── static/
    └── index.html      # Frontend (single-page)
```
2. Open Command Prompt on Windows or Terminal on Mac and run the following lines:
   ```bash
   pip install -r requirements.txt
   ```
   ```bash
   python app.py
   ```
3. Open your browser and go to [http://localhost:5000](http://localhost:5000)
## How to Use
Data Generation:
- Choose a distribution from the dropdown (Normal, Uniform, Bimodal Normal, Poisson, Exponential)
- Click "Generate" to sample 100–1000 points with random parameters + noise
- A beeswarm plot with rug marks appears showing the raw data
Density Estimation:
- Enter a bin width `h` in the text box
- Click "Estimate" to compute and display the histogram density estimate