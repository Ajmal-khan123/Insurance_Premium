# Insurance Premium Category Predictor

A machine learning web app that predicts a person's insurance premium category (Low, Medium or High). It uses a scikit-learn Random Forest model, a FastAPI backend and an HTML/JavaScript frontend.

## Features

- Prediction from age, weight, height, income, smoking status, city and occupation
- Input validation with Pydantic
- Automatic feature engineering in the API
- Web form with a live BMI indicator
- Interactive API documentation at `/docs`

## Model

| Item | Detail |
|---|---|
| Algorithm | `RandomForestClassifier` (`random_state=42`) |
| Dataset | 250 rows, 7 input columns, 1 target |
| Split | 80% training, 20% testing |
| Test accuracy | 82% (on 50 test rows) |

### Engineered features

| Feature | Rule |
|---|---|
| `bmi` | weight / height² |
| `Age_group` | young (< 25), adult (25–44), Middle Age (45–59), Senior (60+) |
| `life_style_risk` | High: smoker with BMI > 30. medium: smoker with BMI > 27. low: everyone else |
| `city_tier` | 1, 2 or 3, based on the city lists in the notebook |

The model also uses `income_lpa` and `occupation`.

## Project structure

```
├── app.py                         # FastAPI application
├── index.html                     # Web frontend
├── Insurance_Model.ipynb          # Data preparation and model training
├── insurance_premium_dataset.csv  # Training data
├── Dockerfile                     # Container setup (in progress)
└── model.pkl                      # Created by running the notebook
```

## Getting started

1. Install the dependencies:

   ```bash
   pip install fastapi uvicorn pydantic pandas numpy scikit-learn jupyter
   ```

2. Run all cells in `Insurance_Model.ipynb` to create `model.pkl`.

3. Start the server:

   ```bash
   uvicorn app:app --reload
   ```

4. Open http://127.0.0.1:8000

## API

`POST /predict`

```json
{
  "age": 30,
  "weight": 70,
  "height": 1.70,
  "income_lpa": 10,
  "smoker": false,
  "city": "Mumbai",
  "occupation": "private_job"
}
```

Response:

```json
{ "prediction": "Low" }
```

The value above only illustrates the format.

`occupation` must be one of: `retired`, `unemployed`, `business_owner`, `government_job`, `private_job`, `freelancer`, `student`.

## Known issues

- The feature names and labels in `app.py` do not yet match the training notebook, so `/predict` fails.
- The city tier lists in `app.py` differ from those in the notebook.
- The Dockerfile is incomplete and there is no `requirements.txt` yet.

## Disclaimer

This is a learning project. Its predictions are not real insurance quotes.
