import database

class WasteBackend:
    def __init__(self):
        pass

    def get_reports_data(self, search_query=""):
        return database.fetch_reports(search_query)

    def add_new_report(self, bin_location, user_id, report_type):
        if not bin_location or not report_type:
            return False, "Please enter both the bin location and report type."
        
        success = database.insert_report(bin_location, user_id, report_type)
        if success:
            return True, "Report successfully added and saved to the database."
        else:
            return False, "An error occurred while saving the report to the database."

    def change_status(self, report_id, new_status):
        success = database.update_report_status(report_id, new_status)
        if success:
            return True, "Report status updated successfully."
        return False, "Failed to update report status."

    def remove_report(self, report_id):
        success = database.delete_report(report_id)
        if success:
            return True, "Report deleted/hidden successfully."
        return False, "Failed to delete report."

    def load_users(self):
        return database.get_all_users()