import os

def count_files(directory_path):
    """Recursively count all files in the specified directory and its subdirectories."""
    total_files = 0
    for root, dirs, files in os.walk(directory_path):
        total_files += len(files)
    return total_files

if __name__ == "__main__":
    # Prompt the user for the directory path
    directory_path = input("Enter the directory path to scan: ")
    
    # Check if the directory exists
    if not os.path.exists(directory_path):
        print("The specified directory does not exist.")
        exit(1)
    
    # Count the files
    total_files = count_files(directory_path)
    
    # Display the result
    print(f"The total number of files in the directory and its subdirectories is: {total_files}")