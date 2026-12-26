# AGSI | Business Documentation & Data Analytics

AGSI is an internal company project that brings together executive reports, business process documentation, Excel dashboards, management forms, and Python-based analytics.

The repository gives managers a starting point for reviewing findings, helps business teams locate reference documents and templates, and allows analysts to trace reported results back to the notebooks and scripts that produced them.

## Quick Navigation

| I want to… | Start here |
| --- | --- |
| Review the executive summary | [`AGSI_CEO.pdf`](./AGSI/01_CEO/AGSI_CEO.pdf) |
| Open the executive slide deck | [`AGSI_CEO.pptx`](./AGSI/01_CEO/AGSI_CEO.pptx) |
| Read the full project report | [`AGSI_Report.pdf`](./AGSI/02_Reference/AGSI_Report.pdf) |
| Review the 48 business functions | [`AGSI_48_Functions.pdf`](./AGSI/02_Reference/AGSI_48_Functions.pdf) |
| Open the Excel dashboard | [`AGSI_Dashboard.xlsx`](./AGSI/03_Tools/AGSI_Dashboard.xlsx) |
| Find the management forms | [`AGSI_Manager_Forms.xlsx`](./AGSI/03_Tools/AGSI_Manager_Forms.xlsx) |
| Explore the analysis notebook | [`AGSI_Analysis.ipynb`](./AGSI/04_Analytics/AGSI_Analysis.ipynb) |
| Browse the Persian-language materials | [`AGSI_Persian/`](./AGSI_Persian/) |

## Repository Structure

The tree below shows the main deliverables and selected examples from larger folders. It is not a complete file inventory.
```text
Agis_info/
├── README.md
├── AGSI/
│   ├── 00_README_FA.txt
│   ├── 01_CEO/
│   │   ├── AGSI_CEO.pdf
│   │   └── AGSI_CEO.pptx
│   ├── 02_Reference/
│   │   ├── AGSI_48_Functions.pdf
│   │   ├── AGSI_48_Functions.pptx
│   │   ├── AGSI_Report.docx
│   │   └── AGSI_Report.pdf
│   ├── 03_Tools/
│   │   ├── AGSI_Dashboard.xlsx
│   │   ├── AGSI_Manager_Forms.xlsx
│   │   └── Blank_Forms/
│   │       ├── 01_COGS.xlsx
│   │       ├── 02_Returns.xlsx
│   │       ├── 03_Stock.xlsx
│   │       └── ... additional templates
│   ├── 04_Analytics/
│   │   ├── AGSI_Analysis.ipynb
│   │   ├── agsi_analysis.py
│   │   ├── areas.py
│   │   ├── areas_48.json
│   │   ├── data_requests.json
│   │   ├── requirements.txt
│   │   ├── run.py
│   │   └── results/
│   │       ├── key_metrics.csv
│   │       ├── months.csv
│   │       ├── returns.csv
│   │       └── ... additional analysis outputs
│   └── 06_Sources/
│       └── Sources_FA.txt
└── AGSI_Persian/
├── 00_README_FA.txt
├── 01_CEO/
│   ├── AGSI_CEO.pdf
│   └── AGSI_CEO.pptx
├── 02_Reference/
│   ├── AGSI_48_Functions.pdf
│   ├── AGSI_48_Functions.pptx
│   