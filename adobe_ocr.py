import os
import logging
from pdfservices.sdk.auth.credentials import Credentials
from pdfservices.sdk.client_context import ClientContext
from pdfservices.sdk.exception.sdk_exception import SDKException
from pdfservices.sdk.exception.service_usage_exception import ServiceUsageException
from pdfservices.sdk.exception.service_api_exception import ServiceApiException
from pdfservices.sdk.io.file_ref import FileRef
from pdfservices.sdk.operation.ocr.ocr_operation import OcrOperation

# Setup logging
logging.basicConfig(level=os.environ.get("LOGLEVEL", "INFO"))

def adobe_ocr_pdf(input_path, output_path):
    """
    Performs OCR on a PDF file using the Adobe PDF Services API.
    Returns True on success, False on failure.
    """
    try:
        # Get credentials from environment variables
        client_id = os.getenv("PDF_SERVICES_CLIENT_ID")
        client_secret = os.getenv("PDF_SERVICES_CLIENT_SECRET")

        if not client_id or not client_secret:
            logging.error("Missing PDF_SERVICES_CLIENT_ID or PDF_SERVICES_CLIENT_SECRET environment variables.")
            raise ValueError("Adobe PDF Services credentials are not configured.")

        # Create credentials instance
        credentials = Credentials.service_principal_credentials_builder(). \
            with_client_id(client_id). \
            with_client_secret(client_secret). \
            build()

        # Create client context instance
        client_context = ClientContext.create(credentials)

        # Create a new OCR operation
        ocr_operation = OcrOperation.create_new()

        # Set operation input from a source file
        source = FileRef.create_from_local_file(input_path)
        ocr_operation.set_input(source)

        # Execute the operation
        result = ocr_operation.execute(client_context)

        # Save the result to the specified location
        result.save_as(output_path)

        logging.info(f"Successfully OCR'd PDF with Adobe and saved to {output_path}")
        return True

    except (ServiceApiException, ServiceUsageException, SDKException, ValueError) as e:
        logging.exception(f"Exception encountered while using Adobe PDF Services: {e}")
        return False
