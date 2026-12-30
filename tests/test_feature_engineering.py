import pandas as pd

from src.data_pipeline import DataPipeline


def test_data_pipeline_extracts_one_row_per_user():
    users = pd.DataFrame({"user_id": ["USER_1", "USER_2"]})
    activities = pd.DataFrame(
        [
            {
                "user_id": "USER_1",
                "timestamp": "2026-01-01 22:00:00",
                "activity_type": "data_download",
                "status": "success",
                "action_type": "copy_file",
            }
        ]
    )
    sensitive = pd.DataFrame(
        [
            {
                "user_id": "USER_1",
                "is_after_hours": "True",
                "resource_type": "admin",
            }
        ]
    )
    logins = pd.DataFrame(
        [
            {
                "user_id": "USER_1",
                "timestamp": "2026-01-01 22:00:00",
                "source_ip": "127.0.0.1",
                "login_status": "failed",
                "location": "Remote",
            }
        ]
    )

    result = DataPipeline().extract_features(users, activities, sensitive, logins)

    assert result["user_id"].tolist() == ["USER_1", "USER_2"]
    assert result.loc[0, "downloads_count"] == 1
    assert result.loc[0, "after_hours_access"] == 1
    assert result.loc[0, "failed_logins"] == 1
    assert result.loc[1, "total_activities"] == 0
