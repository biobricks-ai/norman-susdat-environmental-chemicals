import requests
import os

def download_file(url, path):
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

def main():
    # URL for susdat_2019-05-03-225341.csv from Zenodo API response
    url = "https://zenodo.org/api/records/2664078/files/susdat_2019-05-03-225341.csv/content"
    output_path = "download/susdat.csv"
    
    print(f"Downloading {url} to {output_path}...")
    download_file(url, output_path)
    print("Download complete.")

if __name__ == "__main__":
    main()
