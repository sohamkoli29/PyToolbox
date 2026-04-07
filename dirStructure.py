import os
import fnmatch
from pathlib import Path
from datetime import datetime


class CodeAggregator:
    def __init__(self, root_folder, output_file=None):
        self.root_folder = root_folder
        self.output_file = output_file or f"combined_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        # Only useful source extensions
        self.code_extensions = {
            '.py', '.java', '.cpp', '.c', '.h', '.hpp',
            '.js', '.ts', '.jsx', '.tsx',
            '.html', '.css', '.scss',
            '.php', '.go', '.rs',
            '.sql', '.json', '.yaml', '.yml',
            '.md'
        }

        # Common ignored directories
        self.common_ignored_dirs = {
            '.git', '__pycache__', 'node_modules',
            'venv', '.venv', 'env',
            'dist', 'build', 'target',
            '.idea', '.vscode',
            'coverage', '.nyc_output',
            'logs'
        }

        # Next.js specific ignored folders
        self.nextjs_ignored_dirs = {
            '.next',
            'out',
            '.turbo',
            '.vercel'
        }

        # Files to ignore
        self.ignored_file_patterns = {
            'package-lock.json',
            'yarn.lock',
            'pnpm-lock.yaml',
            '*.log',
            '*.min.js',
            '*.min.css',
            '.env',
            '.env.local',
            '.env.development',
            '.env.production'
        }

        self.scanned_files = []

    def should_ignore(self, path):
        path_obj = Path(path)

        # Only allow backend and frontend folders
       

        # Ignore common directories
        if any(part in self.common_ignored_dirs for part in path_obj.parts):
            return True

        # If inside frontend, apply Next.js ignores
        if 'frontend' in path_obj.parts:
            if any(part in self.nextjs_ignored_dirs for part in path_obj.parts):
                return True

        # Ignore specific file patterns
        if path_obj.is_file():
            filename = path_obj.name
            for pattern in self.ignored_file_patterns:
                if fnmatch.fnmatch(filename, pattern):
                    return True

        return False

    def is_code_file(self, file_path):
        return Path(file_path).suffix.lower() in self.code_extensions

    def get_file_content(self, file_path):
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
        print(f"Scanning project: {self.root_folder}")
        print("=" * 60)

        for root, dirs, files in os.walk(self.root_folder):
            dirs[:] = [d for d in dirs if not self.should_ignore(os.path.join(root, d))]

            for file in files:
                file_path = os.path.join(root, file)
                if not self.should_ignore(file_path) and self.is_code_file(file_path):
                    self.scanned_files.append(file_path)

        print(f"Found {len(self.scanned_files)} code files")
        return self.scanned_files

    def combine_files(self):
        print(f"\nCreating output file: {self.output_file}")
        print("=" * 60)

        with open(self.output_file, 'w', encoding='utf-8') as output:
            output.write("=" * 80 + "\n")
            output.write("FULL STACK PROJECT CODE EXPORT\n")
            output.write(f"Root: {os.path.abspath(self.root_folder)}\n")
            output.write(f"Generated: {datetime.now()}\n")
            output.write(f"Total Files: {len(self.scanned_files)}\n")
            output.write("=" * 80 + "\n\n")

            for i, file_path in enumerate(self.scanned_files, 1):
                relative_path = os.path.relpath(file_path, self.root_folder)
                file_size = os.path.getsize(file_path)

                output.write("\n" + "=" * 80 + "\n")
                output.write(f"FILE {i:04d}: {relative_path}\n")
                output.write(f"Size: {file_size} bytes\n")
                output.write("=" * 80 + "\n")

                content = self.get_file_content(file_path)
                output.write(content)

                if content and not content.endswith('\n'):
                    output.write('\n')

                print(f"[{i}/{len(self.scanned_files)}] Added: {relative_path}")

        print("\n✅ Code aggregation completed successfully!")

    def run(self):
        if not os.path.exists(self.root_folder):
            print("❌ Root folder does not exist!")
            return

        self.scan_folder()
        self.combine_files()
        print(f"\n📁 Output file created at: {os.path.abspath(self.output_file)}")


def main():
    # CHANGE THIS TO YOUR PROJECT ROOT
    ROOT_FOLDER = ""

    aggregator = CodeAggregator(ROOT_FOLDER)
    aggregator.run()


if __name__ == "__main__":
    main()
