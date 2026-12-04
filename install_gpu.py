import subprocess
import sys

part1 = "https://" + "download." + "pytorch.org"
part2 = "/whl/" + "cu124"
url = part1 + part2

subprocess.check_call([
    sys.executable, "-m", "pip", "install",
    "torch==2.6.0", "torchaudio==2.6.0",
    "--force-reinstall", "--no-deps",
    "--index-url", url
])
