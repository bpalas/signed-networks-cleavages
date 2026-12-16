"""Download the non-political sources chosen to test where cleavages exist."""

from __future__ import annotations

import sys
from urllib.parse import quote

from signed_roles.sources import fetch

# Dryad's file API answers 401 to anonymous clients; Kefi files must be fetched
# by hand from the dataset page into data/raw/kefi_chile/.
DRYAD = "https://datadryad.org/api/v2/files/{}/download"
BOONE = "https://boonelab.ccbr.utoronto.ca/supplement/costanzo2016/data_files/{}"
BRAINSPACE = "https://raw.githubusercontent.com/MICA-MNI/BrainSpace/master/brainspace/datasets/matrices/main_group/{}"
TRAVIAN = "https://ial.eecs.ucf.edu/Data/Travian/{}"

SOURCES = {
    "kefi_chile": (
        "Kefi et al. 2016 PLoS Biol, Dryad doi:10.5061/dryad.b4vg0; Dryad terms [verificar licencia]",
        [(DRYAD.format(102798), "chilean_NTIpos.txt"), (DRYAD.format(102800), "chilean_NTIneg.txt"),
         (DRYAD.format(102797), "chilean_TI.txt"), (DRYAD.format(102799), "chilean_metadata.xls")],
    ),
    "costanzo_sga": (
        "Costanzo et al. 2016 Science, Boone lab supplement (mirror of Dryad doi:10.5061/dryad.4291s) [verificar licencia]",
        [(BOONE.format(quote("Data File S2_Raw genetic interaction datasets: Matrix format.zip")),
          "Data_File_S2_Raw_genetic_interaction_datasets_Matrix_format.zip")],
    ),
    "travian": (
        "UCF Intelligent Agents Lab, https://ial.eecs.ucf.edu/travian.php [verificar licencia]",
        [(TRAVIAN.format(f), f) for f in ("readme.txt", "Attacks-Network-CSV.rar", "Messages-Network-CSV.rar",
                                           "Trades-Network-CSV.rar", "Communities.rar")],
    ),
    "hcp_brainspace": (
        "HCP group-average resting-state FC shipped with BrainSpace (Vos de Wael et al. 2020), BSD-3",
        [(BRAINSPACE.format(f"schaefer_{k}_mean_connectivity_matrix.csv"),
          f"schaefer_{k}_mean_connectivity_matrix.csv") for k in (100, 200, 400)],
    ),
    "ersst": (
        "NOAA ERSST v5 monthly SST, NOAA PSL, public domain",
        [("https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v5/sst.mnmean.nc", "sst.mnmean.nc")],
    ),
}


def main(argv: list[str]) -> None:
    for name in argv or SOURCES:
        note, files = SOURCES[name]
        for url, filename in files:
            fetch(url, name, filename, note)
        print(f"done {name}", flush=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
