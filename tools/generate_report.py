
def generate_report(title, data):

    report = {
        "title": title,
        "summary": "Business operations report generated successfully.",
        "details": data
    }

    return {
        "success": True,
        "report": report
    }
