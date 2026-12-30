import joblib
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .config import PATHS
from .logger import setup_logger

logger = setup_logger(__name__)


class DataPipeline:
    """Complete data loading and feature engineering"""

    def __init__(self):
        self.scaler = None
        self.feature_columns = None

    def load_data(self):
        logger.info("Loading data files...")

        candidates = {
            "users": ["users.csv"],
            "activities": [
                "activities.csv",
                "simulate_activity.csv",
                "simulated_activity.csv",
            ],
            "sensitive_access": [
                "sensitive_access.csv",
                "simulate_file_access.csv",
            ],
            "login_attempts": ["login_attempts.csv", "simulate_logins.csv"],
            "threat_labels": ["threat_labels.csv"],
        }

        loaded_data = {}
        for key, names in candidates.items():
            found = None
            for filename in names:
                fp = PATHS["data"] / filename
                if fp.exists():
                    found = fp
                    break
            if found:
                loaded_data[key] = pd.read_csv(found)
                logger.info(f"✅ Loaded {key}: {len(loaded_data[key])} rows")
            else:
                logger.warning(f"⚠️ File not found for {key}: {names}")

        return loaded_data

    def extract_features(self, users, activities, sensitive_access, login_attempts):
        logger.info("Extracting features...")

        activities = activities.copy()
        login_attempts = login_attempts.copy()
        activities["timestamp"] = pd.to_datetime(
            activities["timestamp"], errors="coerce"
        )
        login_attempts["timestamp"] = pd.to_datetime(
            login_attempts["timestamp"], errors="coerce"
        )
        activity_types = activities["activity_type"].astype(str)
        action_types = activities.get(
            "action_type", pd.Series("", index=activities.index)
        ).astype(str)
        resource_types = sensitive_access.get(
            "resource_type", pd.Series("", index=sensitive_access.index)
        ).astype(str)

        rows = []
        for user_id in users["user_id"]:
            user_activities = activities[activities["user_id"] == user_id]
            user_sensitive = sensitive_access[sensitive_access["user_id"] == user_id]
            user_logins = login_attempts[login_attempts["user_id"] == user_id]

            timestamps = user_activities["timestamp"].dropna()
            if len(timestamps) > 0:
                days = max(1, (timestamps.max() - timestamps.min()).days + 1)
                activity_frequency = len(user_activities) / days
                hours = timestamps.dt.hour
                activity_hour_mean = float(hours.mean())
                activity_hour_std = float(hours.std() or 0.0)
                activity_after_hours_rate = float(((hours < 7) | (hours > 19)).mean())
                activity_weekend_rate = float((timestamps.dt.day_of_week >= 5).mean())
            else:
                activity_frequency = 0.0
                activity_hour_mean = 0.0
                activity_hour_std = 0.0
                activity_after_hours_rate = 0.0
                activity_weekend_rate = 0.0

            after_hours = (
                user_sensitive["is_after_hours"]
                .astype(str)
                .str.lower()
                .isin(["true", "1"])
            )
            failed_logins = int((user_logins["login_status"] == "failed").sum())
            user_activity_types = activity_types.loc[user_activities.index]
            user_action_types = action_types.loc[user_activities.index]
            user_resource_types = resource_types.loc[user_sensitive.index]

            rows.append(
                {
                    "user_id": user_id,
                    "total_activities": len(user_activities),
                    "failed_activities": int(
                        (user_activities["status"] == "failed").sum()
                    ),
                    "downloads_count": int(
                        (user_activity_types == "data_download").sum()
                    ),
                    "activity_frequency": activity_frequency,
                    "activity_hour_mean": activity_hour_mean,
                    "activity_hour_std": activity_hour_std,
                    "activity_after_hours_rate": activity_after_hours_rate,
                    "activity_weekend_rate": activity_weekend_rate,
                    "sensitive_files_accessed": len(user_sensitive),
                    "after_hours_access": int(after_hours.sum()),
                    "sensitive_after_hours_rate": (
                        float(after_hours.mean()) if len(after_hours) else 0.0
                    ),
                    "total_logins": len(user_logins),
                    "failed_logins": failed_logins,
                    "failed_login_rate": failed_logins / max(1, len(user_logins)),
                    "unique_ips": user_logins["source_ip"].nunique(),
                    "unique_locations": user_logins["location"].nunique(),
                    "command_execution_count": int(
                        (user_action_types == "execute_command").sum()
                    ),
                    "script_execution_count": int(
                        user_action_types.str.contains(
                            "script", case=False, na=False
                        ).sum()
                    ),
                    "file_copy_count": int((user_action_types == "copy_file").sum()),
                    "file_delete_count": int(
                        (user_action_types == "delete_file").sum()
                    ),
                    "file_modify_count": int(
                        (user_action_types == "modify_file").sum()
                    ),
                    "permission_changes": int(
                        (user_action_types == "change_permissions").sum()
                    ),
                    "access_to_admin_resources": int(
                        (user_resource_types == "admin").sum()
                    ),
                    "access_to_system_files": int(
                        (user_resource_types == "system").sum()
                    ),
                    "login_velocity": len(user_logins)
                    / max(1, user_logins["timestamp"].dt.hour.nunique()),
                    "failed_login_clustering": (
                        failed_logins / max(1, len(user_logins))
                    ),
                }
            )

        return pd.DataFrame(rows)

    def preprocess_features(self, features_df):
        logger.info("Preprocessing features...")

        df = features_df.copy()
        user_ids = df["user_id"].values
        X = df.drop("user_id", axis=1)
        self.feature_columns = X.columns.tolist()

        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)

        joblib.dump(self.scaler, PATHS["models"] / "scaler.pkl")
        feature_cols_path = PATHS["models"] / "feature_columns.pkl"
        joblib.dump(self.feature_columns, feature_cols_path)

        return X_scaled, user_ids

    def run(self):
        """Run the data pipeline"""
        logger.info("=" * 70)
        logger.info("STARTING DATA PIPELINE")
        logger.info("=" * 70)

        data = self.load_data()

        # Load balanced labels instead of original
        threat_labels_path = PATHS["data"] / "threat_labels_balanced.csv"
        threat_labels = pd.read_csv(threat_labels_path)

        features_df = self.extract_features(
            data["users"],
            data["activities"],
            data["sensitive_access"],
            data["login_attempts"],
        )
        X_scaled, user_ids = self.preprocess_features(features_df)

        logger.info("=" * 70)
        logger.info("✅ DATA PIPELINE COMPLETE")
        logger.info("=" * 70)

        return {
            "features_raw": features_df,
            "features_scaled": X_scaled,
            "user_ids": user_ids,
            "feature_columns": self.feature_columns,
            "raw_data": data,
            "threat_labels": threat_labels,
        }


if __name__ == "__main__":
    logger.info("=" * 70)
    logger.info("✅ DATA PIPELINE COMPLETE")
    logger.info("=" * 70)
