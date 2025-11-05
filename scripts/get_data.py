import pandas as pd
import os
import json
import tempfile
import shutil
from kaggle.api.kaggle_api_extended import KaggleApi

# API Kaggle
api = KaggleApi()
api.authenticate()

dataset_name = 'mahdimashayekhi/health-and-lifestyle-dataset'
kernel_name = 'malaiarasugraj/data-analysis-on-global-health-statistics-dataset'

# Folder do pobrania plików
download_path = './data'
os.makedirs(download_path, exist_ok=True)

# Pobieranie datasetu
print(f"Pobieranie datasetu: {dataset_name}")
api.dataset_download_files(dataset_name, path=download_path, unzip=True)

# Pobieranie datasetu używanego przez kernel
print(f"\nSprawdzanie źródeł danych dla kernela: {kernel_name}")
with tempfile.TemporaryDirectory() as tmpdir:
    # Pobranie kernela z metadanymi do tymczasowego folderu
    api.kernels_pull(kernel_name, path=tmpdir, metadata=True, quiet=True)
    
    # Odczytanie metadanych kernela
    metadata_file = os.path.join(tmpdir, 'kernel-metadata.json')
    with open(metadata_file, 'r') as f:
        kernel_metadata = json.load(f)
    
    # Pobranie wszystkich datasetów używanych przez kernel
    dataset_sources = kernel_metadata.get('dataset_sources', [])
    print(f"Kernel używa następujących datasetów: {dataset_sources}")
    
    for dataset_source in dataset_sources:
        print(f"\nPobieranie datasetu: {dataset_source}")
        api.dataset_download_files(dataset_source, path=download_path, unzip=True)

# Wczytanie plików CSV do DataFrame
print("\nSzukanie plików CSV...")
csv_files = [f for f in os.listdir(download_path) if f.endswith('.csv')]

if csv_files:
    print(f"Znaleziono pliki CSV: {csv_files}")
    
    # jeden plik CSV
    if len(csv_files) == 1:
        df = pd.read_csv(os.path.join(download_path, csv_files[0]))
        print(f"\nWczytano plik: {csv_files[0]}")
        print(f"Wymiary: {df.shape}")
        print(f"\nPierwsze wiersze:\n{df.head()}")
    else:
        # wiele plików CSV
        dataframes = {}
        for file in csv_files:
            file_path = os.path.join(download_path, file)
            dataframes[file] = pd.read_csv(file_path)
            print(f"\nWczytano: {file} - wymiary: {dataframes[file].shape}")
        
        df = dataframes[csv_files[0]]
else:
    print("Nie znaleziono plików CSV!")
print("\nInformacje o danych:")
print(df.info())
print("\nStatystyki:")
print(df.describe())
