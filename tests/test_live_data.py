
from unittest.mock import patch, Mock
from tools.fetch_live_data import fetch_live_data

@patch("tools.fetch_live_data.requests.get")
def test_fetch_live_data(mock_get):

    response = Mock()

    response.json.return_value = {
        "result": "success",
        "rates": {
            "INR": 90.5
        },
        "time_last_update_utc": "Test Date"
    }

    response.raise_for_status.return_value = None
    mock_get.return_value = response

    result = fetch_live_data("USD", "INR")

    assert result["success"] is True
    assert result["rate"] == 90.5
