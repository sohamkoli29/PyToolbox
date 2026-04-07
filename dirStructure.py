import os
import fnmatch
from pathlib import Path
from datetime import datetime

class CodeAggregator:
    def __init__(self, root_folder, output_file=None, code_extensions=None):
        self.root_folder = root_folder
        self.output_file = output_file or f"combined_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        self.code_extensions = code_extensions or {
            '.py', '.java', '.cpp', '.c', '.h', '.hpp', '.js', '.ts', '.jsx', '.tsx',
            '.html', '.htm', '.css', '.scss', '.less', '.php', '.rb', '.go', '.rs',
            '.swift', '.kt', '.cs', '.sql', '.xml', '.json', '.yaml', '.yml', 
            '.md', '.txt', '.sh', '.bash', '.bat', '.ps1', '.r', '.m', '.scala',
            '.pl', '.pm', '.lua', '.dart', '.vue', '.svelte', '.elm'
        }
        self.ignored_dirs = {
            '.git', '__pycache__', 'node_modules', 'venv', '.venv', 'env', '.env',
            'dist', 'build', 'target', '.idea', '.vscode', 'vendor', 'bin', 'obj',
            'packages', 'coverage', '.nyc_output', 'logs'
        }
        self.ignored_files = {
            'package-lock.json', 'yarn.lock', '.DS_Store', 'thumbs.db',
            '*.min.js', '*.min.css', '*.log'
        }
        self.scanned_files = []
        
    def should_ignore(self, path):
        """Check if path should be ignored"""
        path_obj = Path(path)
        
        # Check ignored directories
        if any(part in self.ignored_dirs for part in path_obj.parts):
            return True
            
        # Check ignored files
        if path_obj.is_file():
            filename = path_obj.name
            if filename in self.ignored_files:
                return True
            for pattern in self.ignored_files:
                if fnmatch.fnmatch(filename, pattern):
                    return True
                    
        return False
    
    def is_code_file(self, file_path):
        """Check if file is a code file based on extension"""
        return Path(file_path).suffix.lower() in self.code_extensions
    
    def get_file_content(self, file_path):
        """Read file content with proper encoding handling"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                return f"// ERROR reading file: {str(e)}\n"
        except Exception as e:
            return f"// ERROR reading file: {str(e)}\n"
    
    def scan_folder(self):
        """Recursively scan folder and collect all code files"""
        print(f"Scanning folder: {self.root_folder}")
        print("=" * 60)
        
        for root, dirs, files in os.walk(self.root_folder):
            # Remove ignored directories from os.walk
            dirs[:] = [d for d in dirs if not self.should_ignore(os.path.join(root, d))]
            
            for file in files:
                file_path = os.path.join(root, file)
                if not self.should_ignore(file_path) and self.is_code_file(file_path):
                    self.scanned_files.append(file_path)
        
        print(f"Found {len(self.scanned_files)} code files")
        return self.scanned_files
    
    def print_directory_structure(self):
        """Print the directory structure"""
        print("\n" + "=" * 60)
        print("DIRECTORY STRUCTURE")
        print("=" * 60)
        
        def print_tree(directory, prefix="", is_last=True):
            path = Path(directory)
            
            # Skip ignored directories
            if self.should_ignore(directory):
                return
                
            connector = "└── " if is_last else "├── "
            print(f"{prefix}{connector}{path.name}/")
            
            try:
                # Get all items in directory
                items = []
                for item in path.iterdir():
                    if not self.should_ignore(item):
                        items.append(item)
                
                # Sort: directories first, then files
                items.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
                
                for index, item in enumerate(items):
                    is_last_item = index == len(items) - 1
                    new_prefix = prefix + ("    " if is_last else "│   ")
                    
                    if item.is_dir():
                        print_tree(item, new_prefix, is_last_item)
                    else:
                        file_connector = "└── " if is_last_item else "├── "
                        file_indicator = " 📄" if self.is_code_file(item) else " 📝"
                        print(f"{new_prefix}{file_connector}{item.name}{file_indicator}")
                        
            except PermissionError:
                print(f"{prefix}    └── [Permission Denied]")
        
        print_tree(self.root_folder)
    
    def combine_code_into_single_file(self):
        """Combine all code files into a single output file"""
        print(f"\nCombining code into: {self.output_file}")
        print("=" * 60)
        
        with open(self.output_file, 'w', encoding='utf-8') as output:
            # Write header
            output.write("=" * 80 + "\n")
            output.write(f"COMBINED CODE EXTRACTOR\n")
            output.write(f"Root Folder: {os.path.abspath(self.root_folder)}\n")
            output.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            output.write(f"Total Files: {len(self.scanned_files)}\n")
            output.write("=" * 80 + "\n\n")
            
            # Process each file
            for i, file_path in enumerate(self.scanned_files, 1):
                relative_path = os.path.relpath(file_path, self.root_folder)
                file_size = os.path.getsize(file_path)
                
                # Write file header
                output.write("\n" + "=" * 80 + "\n")
                output.write(f"FILE {i:04d}: {relative_path}\n")
                output.write(f"Size: {file_size} bytes\n")
                output.write("=" * 80 + "\n")
                
                # Write file content
                content = self.get_file_content(file_path)
                output.write(content)
                
                # Add newline if file doesn't end with one
                if content and not content.endswith('\n'):
                    output.write('\n')
                
                print(f"Processed [{i:04d}/{len(self.scanned_files):04d}]: {relative_path}")
        
        print(f"\n✅ Successfully combined {len(self.scanned_files)} files into: {self.output_file}")
    
    def generate_summary(self):
        """Generate summary statistics"""
        print("\n" + "=" * 60)
        print("SCAN SUMMARY")
        print("=" * 60)
        
        # File type statistics
        ext_stats = {}
        total_size = 0
        
        for file_path in self.scanned_files:
            ext = Path(file_path).suffix.lower()
            ext_stats[ext] = ext_stats.get(ext, 0) + 1
            total_size += os.path.getsize(file_path)
        
        print(f"Root folder: {os.path.abspath(self.root_folder)}")
        print(f"Total code files: {len(self.scanned_files)}")
        print(f"Total size: {total_size:,} bytes ({total_size/1024/1024:.2f} MB)")
        print(f"Output file: {self.output_file}")
        
        print("\nFile type breakdown:")
        for ext, count in sorted(ext_stats.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(self.scanned_files)) * 100
            print(f"  {ext or 'no extension':8} : {count:4d} files ({percentage:5.1f}%)")
    
    def run(self):
        """Main method to run the complete process"""
        try:
            # Verify root folder exists
            if not os.path.exists(self.root_folder):
                print(f"❌ Error: Folder '{self.root_folder}' does not exist!")
                return
            
            # Scan folder
            self.scan_folder()
            
            # Print directory structure
            self.print_directory_structure()
            
            # Combine files
            self.combine_code_into_single_file()
            
            # Generate summary
            self.generate_summary()
            
            return self.output_file
            
        except Exception as e:
            print(f"❌ An error occurred: {str(e)}")
            return None

def main():
    """Main function with configuration"""
    
    # CONFIGURATION - Modify these values as needed
    ROOT_FOLDER = "{folder path}"  # Change this to your target folder
    OUTPUT_FILE = f"combined_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    # Custom code extensions (optional - modify if needed)
    CUSTOM_EXTENSIONS = {
        '.py', '.java', '.js', '.ts', '.jsx', '.tsx', '.html', '.css',
        '.cpp', '.c', '.h', '.php', '.rb', '.go', '.rs', '.sql', '.xml',
        '.json', '.yaml', '.yml', '.md', '.txt', '.sh'
    }
    
    # Create aggregator and run
    aggregator = CodeAggregator(
        root_folder=ROOT_FOLDER,
        output_file=OUTPUT_FILE,
        code_extensions=CUSTOM_EXTENSIONS
    )
    
    result_file = aggregator.run()
    
    if result_file:
        print(f"\n🎉 Process completed successfully!")
        print(f"📁 Output file: {os.path.abspath(result_file)}")
    else:
        print("\n❌ Process failed!")

# Quick usage function
def quick_scan(folder_path):
    """Quick function to scan a folder immediately"""
    aggregator = CodeAggregator(folder_path)
    return aggregator.run()

if __name__ == "__main__":
    # Example usage:
    # quick_scan("/path/to/your/project")  # Uncomment for quick use
    
    main()
