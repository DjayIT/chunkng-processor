'''
Script:  Scripting Assignment 4
Author:  DJ McAmis
Date:    September 2024
Version: 0.99
Purpose: Processes large files in chunks of 65,535 bytes. Uses regex in python to search for emails and URLs.
'''

''' IMPORT STANDARD LIBRARIES '''
import re
import os

''' IMPORT 3RD PARTY LIBRARIES '''
from prettytable import PrettyTable

''' DEFINE PSEUDO CONSTANTS '''
largeFile = 'mem.raw'
chunkSize = 65535  # Process the files in 65,535 byte chunks

print("CYBV 312 Assignment 4 -- DJ McAmis")

''' LOCAL FUNCTIONS '''


def chunkFile(largeFile, chunkSize):  # Process the file in chunks
    '''
        Process the file in chunks
        Verifies if the specified file exists, then processes it in 65,535-byte chunks.
        It yields each chunk of data for further processing.

        return: Yields each file chunk (binary data).
    '''

    if os.path.isfile(largeFile):  # Verify file is real
        fileSize = os.path.getsize(largeFile)

        # Display details of file
        print("\nProcessing file: ", largeFile)
        print("Total FileSize:  ", "{:,}".format(fileSize), "Bytes")
        print("Chunking:        ", "{:,}".format(chunkSize), "Bytes\n")

        bytesProcessed = 0

        # Open and Loop through the file by chunk
        with open(largeFile, 'rb') as targetFile:
            while True:
                fileChunk = targetFile.read(chunkSize)
                bytesProcessed += len(fileChunk)
                if not fileChunk:  # Break if no more data
                    print("\nProcessed:", "{:,}".format(bytesProcessed), "in chunks of:", "{:,}".format(chunkSize),
                          "Bytes\n")
                    break
                yield fileChunk  # Yield each chunk for further processing

    else:
        print(largeFile, "is not a valid file")
        sys.exit("Script Aborted")


def reSearch(largeFile):
    '''
        Searches for email addresses and URLs in the provided file
        This function processes the specified file in chunks and applies regular expressions to find
        email addresses and URLs within the file.

        return: Two dictionaries containing the counts of found email addresses and URLs.
    '''

    print("\nSearching for matches in: ", largeFile)

    # Define the regular expression for emails shown in example script
    emailPattern = re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,4}')

    # Define the regular expression for URLs (as provided in the assignment)
    urlPattern = re.compile(rb'\w+:\/\/[\w@][\w.:@]+\/?[\w\.?=%&=\-@/$,]*')

    emailMatches = {}
    urlMatches = {}

    try:
        # Using the chunkFile generator to process the file
        for fileChunk in chunkFile(largeFile, chunkSize):

            # Search for emails and URLs in the current chunk
            for email in emailPattern.findall(fileChunk):
                email = email.decode('utf-8')  # Decode bytes to string
                emailMatches[email] = emailMatches.get(email, 0) + 1

            for url in urlPattern.findall(fileChunk):
                url = url.decode('utf-8')  # Decode bytes to string
                urlMatches[url] = urlMatches.get(url, 0) + 1

        return emailMatches, urlMatches  # Ensure these dictionaries are returned

    except Exception as err:
        print("Error:", err)
        return {}, {}  # Return empty dictionaries on error


def printPrettyTable(emailCounts, urlCounts, export_html=False):
    '''
        Displays results in a PrettyTable.
        Gives User option to write results to html file.
        This function takes dictionaries of email addresses and URLs along with their occurrences
        and displays them in a pretty table format. The table is sorted by the occurrence count
        in descending order, and the URL table is displayed first.

        return: None (prints PrettyTable to the console).
    '''

    # Sort the dictionary by the count (value) in descending order
    sorted_url_counts = sorted(urlCounts.items(), key=lambda item: item[1], reverse=True)

    # Create and print a pretty table for URLs
    print("\nURLs:")
    urlTable = PrettyTable()
    urlTable.field_names = ["Occurs", "URL"]  # "Occurs" column comes first
    urlTable.align["URL"] = "l"  # Left-align the URL column

    for url, count in sorted_url_counts:  # Fix the order in iteration
        urlTable.add_row([count, url])  # Place count first, then URL

    print(urlTable)

    # Sort the dictionary by the count (value) in descending order
    sorted_email_counts = sorted(emailCounts.items(), key=lambda item: item[1], reverse=True)

    # Create and print a pretty table for emails
    print("\nE-MAILS (Extra):")
    emailTable = PrettyTable()
    emailTable.field_names = ["Occurs", "Email"]  # "Occurs" column comes first
    emailTable.align["Email"] = "l"  # Left-align the Email column

    for email, count in sorted_email_counts:  # Fix the order in iteration
        emailTable.add_row([count, email])  # Place count first, then email

    print(emailTable)

    # Export tables to HTML file if option is enabled
    if export_html:
        with open("results.html", "w") as f:
            f.write("<h1>URLs</h1>")
            f.write(urlTable.get_html_string())  # Write URL table as HTML
            f.write("<h1>Emails (Extra)</h1>")
            f.write(emailTable.get_html_string())  # Write Email table as HTML
        print("\nResults exported to results.html")


''' MAIN ENTRY POINT '''
if __name__ == '__main__':
    # Run the reSearch to find emails and URLs
    emailMatches, urlMatches = reSearch(largeFile)

    # Ask user if they want to export to HTML
    export_choice = input("Do you want to export the results to an HTML file? (y/n): ").strip().lower()
    export_html = export_choice == 'y'

    printPrettyTable(emailMatches, urlMatches, export_html=export_html)
    print("\nEnd of Script")
