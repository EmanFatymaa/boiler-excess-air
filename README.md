# Boiler Excess Air Optimization Project
**Live web app:** https://boiler-excess-air-ndrx8xymfvvth5rae3cvnk.streamlit.app

## 1. Introduction

This project focuses on optimizing excess air in a natural gas-fired boiler to improve combustion efficiency, reduce heat losses, minimize fuel consumption, and decrease carbon dioxide (CO₂) emissions.

In boiler operation, excess air is supplied to ensure complete combustion of fuel. However, too much excess air increases heat losses through flue gases and reduces boiler efficiency. Therefore, finding the optimum excess-air level is important for efficient and economical boiler operation.

This project uses Python programming to analyze combustion, calculate heat losses, evaluate boiler efficiency, and estimate potential fuel and cost savings.

## 2. Objectives

The main objectives of this project are:

- To calculate the theoretical oxygen and air requirements for fuel combustion.
- To analyze combustion products and flue gas composition.
- To calculate different heat losses in the boiler.
- To evaluate boiler efficiency at different excess-air levels.
- To identify the optimum excess-air percentage.
- To estimate fuel savings, cost savings, and CO₂ emission reduction.
- To perform sensitivity analysis under different operating conditions.

## 3. Project Structure

The project is divided into different Python modules:

```text
boiler-excess-air/
│
├── main.py
├── requirements.txt
├── README.md
│
├── src/
│   ├── stoichiometry.py
│   ├── flue_gas.py
│   ├── losses.py
│   ├── optimiser.py
│   └── savings.py
│
└── tests/
    └── test_felder.py
```

## 4. Project Modules

### 4.1 Stoichiometry Module
Calculates the theoretical oxygen and air requirements for combustion. It also validates fuel composition and determines combustion products.

### 4.2 Flue Gas Analysis Module
Analyzes the combustion products and calculates flue gas composition, including CO₂, H₂O, N₂, O₂, and CO.

### 4.3 Heat Loss Calculations Module
Calculates different boiler heat losses, including stack losses and other combustion-related losses, to evaluate overall boiler performance.

### 4.4 Excess Air Optimization Module
Evaluates boiler efficiency at different excess-air percentages and identifies the excess-air level that provides maximum efficiency.

### 4.5 Savings Calculations Module
Estimates fuel savings, financial savings, and reduction in CO₂ emissions by comparing baseline and optimized boiler operation.

### 4.6 Main Program
Integrates all the individual modules and runs the complete boiler excess-air optimization process.

## 5. Technologies Used

- Python
- NumPy
- Pandas
- Matplotlib

## 6. Installation Requirements

First, install the required Python libraries:

```bash
pip install -r requirements.txt
```

## 7. How to Run the Project

Run the main program using:

```bash
python main.py
```

The program takes operating conditions as input and performs the complete optimization analysis.

## 8. Overall Project Output

The complete project combines the results of all individual modules into one integrated system.

After successful execution, the program performs the following tasks:

1. Validates the fuel composition.
2. Calculates theoretical oxygen and air requirements.
3. Determines combustion products.
4. Calculates boiler heat losses.
5. Evaluates boiler efficiency at different excess-air levels.
6. Identifies the optimum excess-air percentage.
7. Estimates fuel savings, cost savings, and CO₂ reduction.
8. Performs sensitivity analysis.

### Generated Output Files

| File Name | Description |
|---|---|
| `results.csv` | Contains boiler efficiency results at different excess-air levels. |
| `flue_gas.csv` | Contains combustion product data. |
| `sensitivity.csv` | Contains sensitivity analysis results. |
| `efficiency.png` | Shows the relationship between excess air and boiler efficiency. |

### Output Screenshots

Screenshots of the successfully executed main program and generated efficiency graph can be added here.

## 9. Testing

The project includes a test file to check calculations using reference examples.

Run the test file using:

```bash
python tests/test_felder.py
```

## 10. Module Contributions

The project was completed through the contributions of all group members:

| Module | Member |
|---|---|
| stoichiometry.py | Hamda Tahir |
| savings.py | Junaid Iqbal |
| optimiser.py | Eman Fatima |
| flue_gas.py | Saba Younas |
| losses.py | Abdul Samad khan |
| main.py + README | Muhammad Awais Raza Attari |



## 11. Conclusion

This project demonstrates how Python programming can be used to analyze and optimize boiler combustion. By evaluating different excess-air levels, the project aims to identify operating conditions that improve boiler efficiency, reduce fuel consumption, lower operating costs, and minimize CO₂ emissions.

The integrated program combines stoichiometry, flue gas analysis, heat loss calculations, optimization, and savings estimation into one system.


