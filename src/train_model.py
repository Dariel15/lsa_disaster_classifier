# src/train_model.py
def train_lsa_model(verbose: bool = False):
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.linear_model import LogisticRegression
    from sklearn.utils.class_weight import compute_class_weight
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    import numpy as np
    import joblib
    import os
    import warnings
    from src.preprocess import preprocess

    # Suppress noisy warnings by default
    warnings.filterwarnings("ignore", category=FutureWarning)
    warnings.filterwarnings("ignore", category=UserWarning)

    os.makedirs("models", exist_ok=True)

    # Load Filipino disaster reports (robust read)
    df_filipino = pd.read_csv(
        "data/disaster_reports.csv",
        encoding="utf-8-sig",
        on_bad_lines="skip"
    )
    # Clean/normalize
    df_filipino = df_filipino.rename(columns=lambda c: c.strip().lower())
    if "description" not in df_filipino.columns or "category" not in df_filipino.columns:
        raise ValueError("CSV must have 'description' and 'category' columns")
    df_filipino = df_filipino.dropna(subset=["description", "category"])  # drop missing
    df_filipino["description"] = df_filipino["description"].astype(str).str.strip()
    df_filipino["category"] = df_filipino["category"].astype(str).str.strip().str.lower()
    df_filipino = df_filipino[df_filipino["description"].str.len() >= 3]
    df_filipino = df_filipino[~df_filipino["description"].str.startswith("#")]  # ignore commented rows
    if verbose:
        print(f"✅ Loaded {len(df_filipino)} Filipino disaster reports")
    
    # Load English disaster reports (robust read)
    df_english = pd.DataFrame()
    if os.path.exists("data/english_disaster_reports.csv"):
        df_english = pd.read_csv(
            "data/english_disaster_reports.csv",
            encoding="utf-8-sig",
            on_bad_lines="skip"
        )
        df_english = df_english.rename(columns=lambda c: c.strip().lower())
        if "description" in df_english.columns and "category" in df_english.columns:
            df_english = df_english.dropna(subset=["description", "category"])  # drop missing
            df_english["description"] = df_english["description"].astype(str).str.strip()
            df_english["category"] = df_english["category"].astype(str).str.strip().str.lower()
            df_english = df_english[df_english["description"].str.len() >= 3]
            df_english = df_english[~df_english["description"].str.startswith("#")]  # ignore commented rows
        else:
            df_english = pd.DataFrame(columns=["description", "category"])  # ensure shape
        if verbose:
            print(f"✅ Loaded {len(df_english)} English disaster reports")
    
    # Combine both datasets
    df = pd.concat([df_filipino, df_english], ignore_index=True)
    if verbose:
        print(f"✅ Total training data: {len(df)} reports ({len(df_filipino)} Filipino + {len(df_english)} English)")
    
    # Preprocess all descriptions
    df["clean_desc"] = df["description"].apply(preprocess)

    X_text = df["clean_desc"].values
    y = df["category"].values

    # Use multilingual stop words (English + common Filipino words)
    stop_words = ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
                  'ang', 'ng', 'sa', 'na', 'at', 'ay', 'may', 'mga', 'ito', 'iyan', 'iyon', 'siya', 'sila']

    # Hyperparameter grids
    tfidf_grid = [
        {"max_features": 2000, "ngram_range": (1, 2)},
        {"max_features": 4000, "ngram_range": (1, 2)},
        {"max_features": 4000, "ngram_range": (1, 3)},
    ]
    svd_grid = [100, 200, 300]
    c_grid = [0.3, 1.0, 3.0, 10.0]

    # Compute class weights for balancing
    classes = np.unique(y)
    class_weights = compute_class_weight(class_weight='balanced', classes=classes, y=y)
    class_weight_dict = {cls: w for cls, w in zip(classes, class_weights)}

    best_score = -1.0
    best_cfg = None

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    if verbose:
        print("🔎 Hyperparameter tuning (this may take a moment)...")
    for tfidf_params in tfidf_grid:
        vectorizer = TfidfVectorizer(stop_words=stop_words, **tfidf_params)
        X_tfidf = vectorizer.fit_transform(X_text)

        for n_comp in svd_grid:
            n_components = min(n_comp, X_tfidf.shape[1] - 1) if X_tfidf.shape[1] > 1 else 1
            lsa = TruncatedSVD(n_components=n_components, random_state=42)
            X_lsa = lsa.fit_transform(X_tfidf)

            for C in c_grid:
                clf = LogisticRegression(
                    max_iter=2000,
                    random_state=42,
                    multi_class='ovr',
                    class_weight=class_weight_dict,
                    C=C
                )
                # Weighted F1 across folds
                scores = cross_val_score(clf, X_lsa, y, cv=cv, scoring='f1_weighted', n_jobs=None)
                mean_score = float(np.mean(scores))
                if verbose:
                    print(f"  - tfidf={tfidf_params}, svd={n_components}, C={C} -> f1_w={mean_score:.4f}")

                if mean_score > best_score:
                    best_score = mean_score
                    best_cfg = (tfidf_params, n_components, C)

    if verbose:
        print(f"🏅 Best config: tfidf={best_cfg[0]}, svd={best_cfg[1]}, C={best_cfg[2]} (f1_w={best_score:.4f})")

    # Refit best configuration on all data
    best_tfidf_params, best_n_components, best_C = best_cfg
    vectorizer = TfidfVectorizer(stop_words=stop_words, **best_tfidf_params)
    X_tfidf = vectorizer.fit_transform(X_text)

    lsa = TruncatedSVD(n_components=best_n_components, random_state=42)
    X_lsa = lsa.fit_transform(X_tfidf)

    clf = LogisticRegression(
        max_iter=2000,
        random_state=42,
        multi_class='ovr',
        class_weight=class_weight_dict,
        C=best_C
    )
    clf.fit(X_lsa, y)

    joblib.dump(vectorizer, "models/tfidf_vectorizer.pkl")
    joblib.dump(lsa, "models/lsa_model.pkl")
    joblib.dump(clf, "models/lsa_classifier.pkl")

    # Save cleaned training data for auditing
    df.to_csv("data/cleaned_reports.csv", index=False)

    if verbose:
        print("✅ Training complete. Models saved in 'models/' folder.")
        print(f"✅ Model supports {len(np.unique(y))} disaster categories")
        print("✅ Multilingual support: Filipino and English")
        print(f"✅ Best CV f1_weighted: {best_score:.4f}")
