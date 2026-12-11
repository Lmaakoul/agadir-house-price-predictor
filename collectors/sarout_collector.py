from collectors.base import BaseCollector

class SaroutCollector(BaseCollector):
    source_name = "sarout"

    def collect(self):
        # Add parsing only for pages/endpoints whose automated use is permitted.
        self.log.info("Sarout adapter awaiting an authorized data source.")
        return []

if __name__ == "__main__":
    print(SaroutCollector().collect())
