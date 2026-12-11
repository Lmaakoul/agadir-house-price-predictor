from collectors.base import BaseCollector

class MubawabCollector(BaseCollector):
    source_name = "mubawab"

    def collect(self):
        # Add parsing only for pages/endpoints whose automated use is permitted.
        self.log.info("Mubawab adapter awaiting an authorized data source.")
        return []

if __name__ == "__main__":
    print(MubawabCollector().collect())
