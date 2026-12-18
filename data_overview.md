# VitalDB data overview

[VitalDB](https://vitaldb.net/dataset/) is an open dataset of vital signs recorded during surgery, with clinical records and lab results for the same patients. It covers 6,388 non-cardiac surgery cases from 6,090 patients at Seoul National University Hospital, recorded from August 2016 to June 2017.

Among all data available I focused on the 

| Part | Contents | Format |
|---|---|---|
| Intraoperative signals | 196 signal types, about 486,000 recorded tracks | one `.vital` file per case, or one CSV per track |
| Clinical table | 74 columns per case | CSV (`/cases`) |
| Lab results | 34 blood tests, 928,448 results | CSV (`/labs`) |

All three link through `caseid`. Times are in seconds from the start of the case recording.

Case counts below come from the VitalDB track list, checked in December 2026. They show how many cases list a track, not how many have a usable signal.

## Intraoperative signals

Track names have the form `Device/Parameter`, for example `Solar8000/HR`.

### Waveforms

| Signal | Track | Rate (Hz) | Cases |
|---|---|---|---|
| ECG, lead II | `SNUADC/ECG_II` | 500 | 6,355 |
| ECG, lead V5 | `SNUADC/ECG_V5` | 500 | 3,390 |
| Pulse oximeter (PPG) | `SNUADC/PLETH` | 500 | 6,157 |
| Arterial pressure | `SNUADC/ART` | 500 | 3,645 |
| Femoral arterial pressure | `SNUADC/FEM` | 500 | 127 |
| Central venous pressure | `SNUADC/CVP` | 500 | 1,586 |
| Airway CO2 | `Primus/CO2` | 62.5 | 6,362 |
| Airway pressure | `Primus/AWP` | 62.5 | 6,360 |
| EEG, 2 channels | `BIS/EEG1_WAV`, `BIS/EEG2_WAV` | 128 | 5,871 |
| Esophageal Doppler flow and pressure | `CardioQ/FLOW`, `CardioQ/ABP` | 180 | 29 |

### Cardiac and circulation

| Signal | Example tracks | Cases |
|---|---|---|
| Heart rate | `Solar8000/HR` | 6,387 |
| Cuff blood pressure | `Solar8000/NIBP_SBP`, `NIBP_MBP`, `NIBP_DBP` | about 5,750 |
| Arterial line pressure | `Solar8000/ART_SBP`, `ART_MBP`, `ART_DBP` | about 3,725 |
| ECG ST segment | `Solar8000/ST_II` | 5,978 |
| Central venous pressure | `Solar8000/CVP` | 1,608 |
| Pulmonary artery pressure | `Solar8000/PA_MBP` | 81 |
| Cardiac output, stroke volume and its variation | `EV1000/CO`, `SV`, `SVV` | 617 |
| | `Vigileo/CO`, `SV`, `SVV` | 323 |
| Cardiac output, mixed venous oxygen | `Vigilance/CO`, `SVO2` | about 65 |

### Respiratory

| Signal | Example tracks | Cases |
|---|---|---|
| Oxygen saturation | `Solar8000/PLETH_SPO2` | 6,386 |
| End-tidal CO2 | `Solar8000/ETCO2`, `Primus/ETCO2` | about 6,300 |
| Respiratory rate | `Solar8000/RR_CO2`, `Primus/RR_CO2` | about 6,200–6,300 |
| Inspired and expired oxygen | `Primus/FIO2`, `FEO2` | 6,335 |
| Tidal and minute volume | `Primus/TV`, `MV` | about 6,020 |
| Peak, plateau and end-expiratory pressure | `Primus/PIP_MBAR`, `PPLAT_MBAR`, `PEEP_MBAR` | about 6,000 |
| Lung compliance | `Primus/COMPLIANCE` | 6,017 |
| Ventilator settings | `Primus/SET_TV_L`, `SET_RR_IPPV`, `SET_FIO2` | about 6,000 |

### Brain, anesthesia and temperature

| Signal | Example tracks | Cases |
|---|---|---|
| Depth of anesthesia (bispectral index) | `BIS/BIS` | 5,867 |
| EEG-derived measures | `BIS/SEF`, `SR`, `EMG`, `TOTPOW` | about 5,550–5,580 |
| Cerebral oxygen saturation | `Invos/SCO2_L`, `SCO2_R` | 33 |
| Sevoflurane, inhaled and exhaled | `Primus/INSP_SEVO`, `EXP_SEVO` | 3,687 |
| Desflurane, inhaled and exhaled | `Primus/INSP_DES`, `EXP_DES` | 2,046 |
| Body temperature | `Solar8000/BT` | 5,917 |

### Infusions

Pump tracks give the infusion rate (`_RATE`) and infused volume (`_VOL`). Propofol and remifentanil also have target (`_CT`), plasma (`_CP`) and effect-site (`_CE`) concentrations. The plasma and effect-site values are model estimates, not blood measurements.

| Drug | Track prefix | Cases |
|---|---|---|
| Remifentanil, 20 mcg/mL | `Orchestra/RFTN20` | about 4,770 |
| Propofol, 20 mg/mL | `Orchestra/PPF20` | about 3,510 |
| Rocuronium | `Orchestra/ROC` | 281 |
| Phenylephrine | `Orchestra/PHEN` | 127 |
| Norepinephrine | `Orchestra/NEPI` | 88 |

Other pump drugs each appear in fewer than 100 cases. A rapid infusion device (`FMS/...`) was recorded in 15.

## Clinical table

| Group | Examples |
|---|---|
| Demographics | age, sex, height, weight, BMI |
| Surgery and anesthesia | diagnosis, operation, approach, position, emergency status, ASA class, anesthesia type |
| Times | recording, anesthesia and surgery start and end; admission; discharge |
| Medical history | hypertension, diabetes, ECG and lung function results |
| Preoperative labs | hemoglobin, creatinine, electrolytes, blood gases |
| During surgery | airway and line details, blood loss, urine output, fluids, transfusions, drug doses |
| Outcomes | in-hospital death (57 cases), days in intensive care (1,204 cases with at least one) |

## Lab results

Results run from 3 months before to 3 months after surgery. Tests taken before the recording have a negative time (`dt`).

| Group | Tests | Cases |
|---|---|---|
| Blood count | `wbc`, `hb`, `hct`, `plt` | about 5,400 |
| Electrolytes | `na`, `k`, `cl` | about 5,250–5,400 |
| | `ica`, `p` | 3,745; 2,724 |
| Kidney | `cr`, `bun`, `gfr` | about 5,150 |
| | `ccr` | 242 |
| Liver and protein | `ast`, `alt`, `tbil`, `alb`, `tprot` | about 5,280 |
| | `ammo` | 102 |
| Glucose | `gluc` | 5,091 |
| Clotting | `ptsec`, `pt%`, `ptinr`, `aptt`, `fib` | about 4,300–4,450 |
| Blood gases and lactate | `ph`, `pco2`, `po2`, `hco3`, `sao2`, `lac` | about 3,480 |
| | `be` | 897 |
| Inflammation | `crp`, `esr` | 4,669; 663 |

## Before using the data

- **Signals are not cleaned.** Expect sensor dropouts, electrocautery noise, and false pressure values during blood sampling. In case 1, mean arterial pressure ranges from -70 to 346 mmHg.
- **A listed track may be unusable.** Case 3 lists an arterial line, but its mean pressure never rises above 1 mmHg, and the track is missing from the `.vital` file.
- **Sampling differs by device.** Numeric tracks update every 1 to 7 seconds, so resampling to a shorter interval creates gaps.
- **Some patients appear more than once.** Split training and test sets by `subjectid`, not `caseid`.
- **Anesthesia times are approximate.** Start and end times were recorded at 5-minute intervals.
- **The population is narrow.** All cases come from one hospital and, per the authors, one racial group (Asian).

## Access and license

Data can be loaded with the `vitaldb` Python package or from `https://api.vitaldb.net` (`/cases`, `/trks`, `/labs`, `/{tid}`). [explore.py](src/latchbio_submission/explore.py) downloads and plots example cases.

The data is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite:

> Lee, H.-C. et al. VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Scientific Data* 9, 279 (2022). https://doi.org/10.1038/s41597-022-01411-5
