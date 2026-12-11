from collectors.base import BaseCollector

class AvitoCollector(BaseCollector):
    source_name = "avito"

    def collect(self):
        # Adapter intentionally left unimplemented: use an official/authorized
        # export or a permitted endpoint. Do not bypass CAPTCHA, login walls,
        # rate limits, or other access controls.
        self.log.info("Avito adapter awaiting an authorized data source.")
        return []

if __name__ == "__main__":
    print(AvitoCollector().collect())
