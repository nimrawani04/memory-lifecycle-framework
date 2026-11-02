# MLF experiment E5: the record and rate rules on the LLM pipeline. See PLAN.md, E5.
# One GPU and Internet on; attach the mlf-e1-code dataset.
import base64, glob, hashlib, lzma, os, shutil, subprocess, sys, time, urllib.request, zipfile

WORK = "/kaggle/working"
HOURS = 8
URL = "http://127.0.0.1:11434"
started = time.time()

def sh(command):
    print("$", command[:120], flush=True)
    subprocess.run(["bash", "-o", "pipefail", "-c", command], check=True)

sh("nvidia-smi -L; find /kaggle/input -maxdepth 5 | head -30")
sh("apt-get -qq update > /dev/null; apt-get -qq install -y zstd > /dev/null")
# ollama.com/install.sh returned 504 from Kaggle on 2026-11-09, so take the release directly
sh("curl -fsSL --retry 5 --retry-all-errors --retry-delay 10 https://github.com/ollama/ollama/releases/download/v0.40.15/ollama-linux-amd64.tar.zst | tar --zstd -x -C /usr")

def ready():
    try:
        urllib.request.urlopen(f"{URL}/api/version", timeout=2)
        return True
    except Exception:
        return False

subprocess.Popen(["ollama", "serve"], env=dict(os.environ, OLLAMA_KEEP_ALIVE="-1"), stdout=open(f"{WORK}/ollama.log", "w"), stderr=subprocess.STDOUT)
for _ in range(60):
    if ready():
        break
    time.sleep(1)
assert ready(), "ollama did not start"
for model in ("qwen2.5:7b", "nomic-embed-text"):
    subprocess.run(["ollama", "pull", model], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

archives = glob.glob("/kaggle/input/**/mlf_code.zip", recursive=True)
if archives:
    zipfile.ZipFile(archives[0]).extractall(f"{WORK}/MLF")
else:
    src = os.path.dirname(glob.glob("/kaggle/input/**/mlf/engine.py", recursive=True)[0])
    shutil.copytree(os.path.dirname(src), f"{WORK}/MLF", dirs_exist_ok=True)
assert os.path.exists(f"{WORK}/MLF/bench/noise.py"), "attach the mlf-e1-code dataset"
data = f"{WORK}/MLF/bench/data"
os.makedirs(data, exist_ok=True)
urllib.request.urlretrieve("https://huggingface.co/datasets/ai-hyz/MemoryAgentBench/resolve/main/data/Conflict_Resolution-00000-of-00001.parquet", f"{data}/mab_conflict_resolution.parquet")

sh("pip -q install pyarrow")

code = lzma.decompress(base64.b64decode("/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM4FVEHKtdABFoDE6YYTG445i2YUj6aVNn8JAKT5KJt/xe4B8V+FvVP7oobN+SL8zVj8xgPWUrq1i72uX85iPkKxbZHdJyBbMySg0Z+W/kHf1zm30EvfNDxuVpKb1fQMQz/SJpv+blnQzOTAPJf48eFNrpIrHh5SQzLrhRGT80x9P9+cUG2hA/7IDrjcib9dXy3dB3BD9s/+yQaN4ILW2uZkzLETFdKMzt7qPPwHcUNc8UUY1f2qiI9xwB62iKY7p5sxaIkJyb0Tl7Ha8QWX0Pswra40JYMMjQdgokP4SrsZ+AjehSOSza+7GR3JBw7aQMwwx7/DJNrtyd2sxZZfwMCoDcdv0waDCTRGPtSqUboyVeSQaVD3Jj+9jMZBZmiRU9fI6fnoTB3d1bAdN0cWcMvKHPvsDv0vhvj95WbiTtm9hWeAJhvHz0csaNTHZNuOVygfqoZeQAl8C4SxO76w90jTnPr2YAZooc0CYN062LHDPiYa2SdbDFP5WUh1G1MWCZOibIKfY2ovQysp7uNkr4wWUryxV2MS+TYh2FxtkMOi2grJmo6QJT0YP3XexCDK/XwmJqbHqQrW74HUYF0wYOx5gZd9giM6earxAKIIwgqMBwziwPkx/SoAIPAnNiA02CtnXt1wXlJSLOclgJSC8a/Eq5VQPbatt3X3aAPLvBaXxSP/uYP6EjtXtVXig4UnewmAq5JrzOYLZAfJsLAucvjGOVo4GO0/dQzGs+NcDCr42u6wNRlzmjN9A/uNTwhjCFzs3zJbpqS2gnWAdOilWOtPuqI4VSBCLKhZwcL17hD+R+21y7qLVnqGtU59Bw7slvXFIYBNKBavCtR5vJSyCetxVTLxxch0ewgz7DRIvqVjdpgGjBEvTSJSG5lb0BpFfML4AvP+5PW4IOvtm9OWYq6gYZ3yb2Q6juyc7ZMxCWlZkNTRMG5tbFgLlA/cA8XOSKcOkGDqk1oLHFMkE4XOY+aVnp0o4jZTn7Z/uqZmmGSXhcH+SzgcwEjWpPqXP63dcreUd5VZx+aPDUB6uPn2ApSUx39yTa4HpR4ZUxw/BaUso+ARnSzaDoHetRjNv8W/jErm9vZFrzZONMNRUb7yeSPLDyORZ4V/j6B9vVKlkUdq9YzVonjqTbCtiaIwZttakzk9OI3L2lTPmK5QLQk+W1r6UmjP7GvcTn/VwgZEdxnLeJhvUFQuuef1cI0lyfwyz18Qb0/CsFrJJHKU+Tig5f9JLU9eW9BGEMZshrzubZoq/54c4DNZDK5zmQzkQ2KUl49LEQfMYu93S4vJWM817ArQE/w6E0qYoi1BjN07e2xI7/EVG6S3bikc14jtSuSIoyZA44tRavIOIVYVKEtduTb5OLtdqNIyYdjBw7PYL12SyDBeBlgs2qjPaHQZePYtfhla3uNr0BLLrSjFdvTGLOWxjdVh48FKpmP0XQxX7QRJtopYzIdOMjkah1sU+tHcwTMYQJCVnAyYCzDQBcFUB39Eewk0WqLGkabQ6DeFPtzkuAZAyEkhxQFELysjV9pB/QAnTnjCYNnKu/aFN5gcSCPOVtD4am6r8Usb4B02ghmKvllWkKT3eubn8PDRN7kshK+vYjSt29QE5CTP74IAVsZEOPcBwT6fnfek62LrqWK7pB6oYIfT0gZZbNDr1qiJgtmLcYHmCQH7GXKNjNniUEO3SIkewBzStpVnq5tORyGKZf/fp5c88cInx2tFtpZLHfRSQ5qodGjxsXBmK4aTbeI1sTiFnpF/8douaJNv9ZB2tGybyFKMMTGWuPT3gEViTsTdex6CmbNjh0TbqvqnX/fSJgsxaZAto4AoiRCkEIaHcOhZDIFIG43HuQqX+3T1Yo7fHBE9Z/MNptfDBAkEDmCi1kMjC/4TiERsIBlJU6FyzL2U6TKFQHU2a/tTjgPwv2iuqGknV0nXiMVG09LDRN42Cjxy1V041GXlI0LXOhGaYC88GUUoaYlFGo465f3Y1HDThObon5i97KJtfgv67Tpvn58DKOe7piBKnogmnHPwF4KvNLrQtzZLtYMitTWpK6OjILx+2jE5gF+cHae2//YmjKAw8xf8+btQqS+81I+dr/QeDBsV/J29d+Gi0dlRf+0A/KS2CLMRpqUULZ0FaOXlt6w683Q+F1NeUM5AJYYWCNQaIawTMXpSuqzZ0RPvI8NLC+aruzQUIaABl67MIH9Vd6wAWlmIUX/kPzJ4yhobM5KIg+xWap9bMBsX67y6IkZ0iwfvw1focBHilWU59flwlaRzavRa3+xjjwRnUEnbFswAU11EHyjFK++AXnPDiDvsLNCPtTR6LHdXQFZ2PjsLZj4AgmUH7+KxoE/8MoJu4U9OsDTuPtbpxgXtCLoCYL0xYlL3C/70qA0f8N90GOHBHcfKsFx/V+bnOoEZf9+0WrdDfsnU7q+UHscMeF31Knvf1zVVVtWm085rPfe5Z0EzgQ582nPT0qv8fupIttbMVyNgipK3kCtblovdfcbXFGHMmNghH8fqzkSM5O+4muwX+jufDRu2cRvQdTEv2YCXPY2YFvRkXtK1AbV5JyxzAEa01xiUeIUchbk1Ie/gIbpmbXcWYssJDD1ZstEmqiWMzqONQ2rSNHxE10hL0bcifSfZHYgRLjSfI2wgfrFUSus/+FB5/q9+M4QpFC+bdKgM5G04bao6tPOHzEOVeiPb6g9+/W+3tNV08eD3SGFZAa3K7wtf5RjoLgYU+0I0+p/ua4rHVT+wFTmLeTHc3+ihyy37j+kuYCfwfnOMf1XQNKT4Atejs66JNe1QJb6ydN+rtnAIUza77VhDVZCEytwX5LMwH1mWGSl4oT5/v6/mrZzb0iWAmVyBZbbK2x04F3y7rMuZ1LEx6xm4Ia63dlFqtJg0qJT4Wh6l+l50TbGz44VLTDrgiJde/ja3veDqCBtuWRKHW8bzMeJvJODSLFXRTnrJEi9uRhm66yzI4LUyXQ/eg0GPX/ajPXBD9gYr7UePZaoGTXXHEJ1HUVAhR1MIqmPoCcu/fZF8l0SxtCodahuynd4rHK2gioVbF9u6KUwFOnVC3GYaxXDw2QEkbTdNg2i2HRhZ2gqZwwTPkGuSJ6A35in6410X2JfHlLqCPM/R0w75eEnAEooHmKfGlWCpBPJgRQ8A3ObIT/MXjBuj3pliMdH77cx0FoAZYRCPuOhnw8j775n7W1zJQl4CVff109c5WHO8dVl+pPDEYCnr+0AtmdYBeKFdmMyagK+Wla3uEpwT8A+c7MUAf1J0BSDBtOyyLqrU7SwLEsVQuy5FZw/z5p7U93b08k9IOmpz2v4cJKBlQ+3ex2Zi3lZdmrlfc9dNqGu1kJluw/3d4XTyaMbMK4XEUika3QrMhVw9GA1+f6CBgSoeqmyvZKxkK2EesACm6c3x0WHcXinuq4trXRk5lsULTt0DlnbU6FQXTnPP3lpyyY0q5baZZlKmIiHXL0kfR19mL+DgICuPYvK0mRpa26dRh4A+kl6nOOTjGW9kNuy9e1b0jy7C/m04sebkqzR5VAZkgbeV9983Ar8ycSfR+KuaPoQ5aWkPutgqpJVNKvgblYxe4+wCaUG0vWbbcN97WJ8nG/TzNEYki5G7BHWBuYEXIDxhH46fgefx//2T0wimMdSvBivjgyhOja/HwLmnBxnig3gNs/jw8i9pJDA3cPw7RIByQliQ2jFK4WXlCUz+UCVKtol8Zyl3myVF0Sa0A0tyWMtF67O4g2tR4znKh0lDVTgNdgjlwidbqw7Ybt4Cs2iQfsHsRg0wrWKvP3I4NxOyzVFYPhfYiRnbE9UUruli+Qg9ynqmBrQJj9kIRve8vBNPI+TGPU5ifKx3hq+q02qhnmnbq9IjGZp1C5suBZyKIHzrwn7L47buAwdChoyofglhvIV9fhaimzwh/uvE/k/lKEnt6JMGyb0uQuvU+VUYBMtFWaWQo6ryL7I13NU4kmWCD07lx28y1Awhv2d7VgToAZ9bxcd4H2bzDEj+f4//uRsXGem3hiEK7I5IB8SrKu5lY9cVf4hUwWu2TviazsT7etwEm9GHhQG+HYBTCniuhIHCGXF5S/bpc3463zsfLE4kXWddELNhaSk1Aa6dWqNqbUCMrfJKEioGhl4k0JQrWyXHCfOKjWzE958Y9TtincugCCjSe7HE0EDGVV6hlmL0sVSrDERR0tOlDoxQRAJwVQfm1Vzlqw9mZ1+tJuY5G6ta2up6/SYXRSgQfDI/4Xl2RpNdOY+8dvlQoKRZyrFqJUFnP/STFsZY6yKB1VDhE5gx+OgBsZQ5NC4c+LXCYQR6su5RYhD9dEXuJo211DHwOd/vpyI3L5PRT3LDHXtMWa/6EvTk7UK6Px+KZPQEhUffDY9ygwZv/s3tLjC5n7P0Emm7BVUXYDgTYjN/j4Te9Z+rCShK68/u4ZMy9mjUHc0pkZTwd38dWYVn2e1rSDXRZPHNbT3hF2wGWDH1GFsA0YD/Gm0JxjJL306imcb7YaopQpqZWcjBTuvE0dW2a6m9SMXw3CRBvWIIxgtwET4mASsWIPM0kP8EmPA/HsQQnv4Efui+wRdGfKO+LFARL9N5Mue24qVwicPXYMqc14yD8sX7cV6wZw6OSWbbFZdR+iS+DRVJ2s433wduNN8depaPYfd1V7JQv6c9ZVBXM3Ry0eZxZfR97N/kP7kC9ouyIYNEomHYnAeFek0c3x8P6g3RkCkuvMIz8kU6hhtPUFrFcU6sGyT/edrqqDWfKcXSceQsnukAQQBk72DpSPU0HQU9408oAZMNp8+gKfCwAfxveRR05wupBcneVi35PzefknZ7d2HaYRmgmRpd4Qraw8oCd3iVVuEOlSH3rxOlQppeVAbG7hwNIKjTzq40CPU5Fwj8YcoSL/pHNgbiHdCSaeE0RrKudH9Z2Bx/HXEyVix0FkozpZ85WrfVgA9Ow0jvzPg8YstjXGCHxPsLujbtSOdTtEyzqPFHUcQ5m7iv4mkoa2gxuYOLowRVNj9tmUfuZ5ZANPmPpwjExK4lOmuyhp7clUZMkDSAvGnrvPIp2dnfIh2d42TbgTc/NNMO5jfY8tv7oDQ36j+G0H6nKoJuAAa2dQDeNRlkHM9ivbqnd8sq94xx8Q0LWW2sYsZ+V6Z8AmUxmZKGW6UDiddUYR5vx7RDNQ+dgJ6XkH8xUYGEXkuMRKqPnjitBZwbj0uaMTNOWjnMk1MEY+661PAv4qoapDZNxnlKf3l3L77whqWoyXZtn9OkUCvxVvbzG1g79hHB39il9vtmbEq9RGTXA096IKIrF/KYEA2ix0mc/wMJVu5deSGLowj2C+c4BmXL+Kqi376ggaGMm3YUtxxCHbdQjsoYNd5L0iSs/YnCj/wa2mTaMsjEoCjtQnmJMJ1kgPjX1dT24dkCQ5T4azlFs9FRhOSJaoWK1NLOiqS7NY73a5OASXg8uaDI6lBY2KEpaVOWGQrLtkg5o+9d/GR4tccQ04/thwqY2KsUKw1IsjNH5QdSA6LUk+lZoQkyhPAzvAmD1BpltXc6nAijpsZVl30kor5o8Pn39qJ9r0xEWVNmAyKSSZX+gKWixbzDyf+0Rm0gao1DJF0eSxpnEblkeEpS6DQqj8rlYhlhT/8mcaDAUBv8vQP+XpJYezKHvaQn6L1CGSsdz7mWqU8ybR3XsE2rVL/RQMNMy5PBubXPieO9eWFIyT3pA2QcDwWn66FI7Oi7Gjmub6OyjKd0Zx0Uffn5zbw+ACMqQaWrZJakhBTSJ8wrrznBsfX3byXiRA6hWH1B/nuNK9JJOrcJNu904upquEhMZycadUncEP/6eeAXoy0wK9UydD3V38B1udhkUeA4tDwjcuIRbSziQLrMp2Efo9cOf/T0xOB6kbE/qWaNm0+M1HebEUmWY1z5EL8r7AApBLhJ34JlzKLI77kqS9PqQY1CKt/lEDlVCwFUblWshbtiIqf0Tc4gWk1onGJX2b6phc18TYkS+dE23Qr4wvN1eICPOo3J5YcsYktC65CvahNIGL3yHpuEhbJBJyRci52qQEfKhztMipUc4VtaZdWcenlw81ipDka0CpPDdNaSQi57iRnQjsnydOuzS94jWV/h1oshlEV7KKRvlav1IlPDh7onYdiR73ra5t2iVBumvp8/eQnEEB/iU4/BswJLsQIgUWXkUu6iu65Br2SgTRYdf9iwVjnijRNYWJuTVs8ODtI2AtMjz6LROci/0LAJ6Oqz9IYeK3PS4cRVK6IMCk9mp318WkJAvrxjMvMMmo0hkct17lg4oyaPA0m0yPlLVTZyT+CCsOftVDJKJLrLdbuwGfc5TCFRas4/chPVk6sD5j3BbnaoE03aSVsVdn1OUWDIr4KNyOxE+I6asQhJiRQawJspCzg97n1EYlGXLHyI5qsaJC0RE3I0rte0pNcAL/jUYJJ9UcTP/K29deKQHtc5ERwlZL4q8OZ4flfTPrSyjCKkYf1Ny8VdNOFoz12BbRlIv/qcVZlLPMFYlY7P+999LpFVS7Wck8/SjvP4jTTCINQKEMTUhOYSYJqNmDspwYwk/Yew4Wz1NKvnqwEUhk9J1jn0dRYuA2qqYO5Sd1LvV/NnaYutthsGjScNOzMkjP1c1Csw6IYdwuu/xmD5XNdfzCuqe/Wu2OEwnOQRye/9cdcBmwcAoiquajNyYasw3X2QaIhRXhCXuBbI2HllXi26cOe7YR94RBMNL9lahvNNAeejdl3r7v+7sMSkdSu77lHieiEeoxZbZ26+cV51+34VISmQRdtQf8N1sH/2NUTgzWyrogLqdZ/OV5H2C7Z+P7irVzEvx7eoXVai/FqSHjUaVSUWc6+Xrkc8A2MWLTcwFzoH5oKAmFep1uou/8y+yjyx2lAhXPLvsu/mV2bdX/C7/RZR4id64Xrj7nuF7UKKAAQGJux6ZaTH1xDEl6Ihf4fUNWSFUd8/rs3stZodB7Sphk5lOXAifmN/JhffJ6MkGPfI/wkXdEaW3eWUZpmUIL5L2Q0rF3LSON2KXKgAf/wgFE8MaRHva9Sn3UUbr/8PUzgaCXrfYBUvx025hSq817JMzCVdpYKnDgLVp3fA/bhnM9ATQi7UII5RTsxb/cuRZQXXIMVHEBfS2XOA1+mrGbYJe/O1aDJLhHLX4dtQrssy/ugeMA6LnjIeuasuCATnjVj6dYs0X9lEBOe/7W1nXQJ9HwNHw9FEBlfy8C/Lp0Iel7ajNf4DnesM+MMdjsPh37yQT2XZBzMDFwazCz34oQJMpPJJTwj7NF4mI2MjIpMJ2VN3/Yn5USSbjgl+2v1IDDwULITneZKo6uX7mJTS49gpf1sild7ft0kHIUU7VYf7vM2Rzc/vhbvtb0SZxep8hQYhN0TL6F8Kn/fEXj+gcRj3Xk52vknm+zmDWyqoRhAkHgSxZizDV6aj1cZXbnPNM4ZUzPUerzwuLodHBoLrV0lHeqq9zUCoHiIptMhKRni6xM1YwXzCtHWwdiJjFTJGC7CIZZJ9QwLIfn9PHhd/vS9gBOQloX+8CeDkZjybLxhIKzSMUdmKRTk6WaElCOvIdZbYJtYGQavxlO/1C+WURPNSi+6U0pbJ9HHDICKiGVm1Qt2BePMxUwxIiukzrdyDIgmzhjfbIaNKkI3I1haEJ+ZUigmTXBR6ejuzV+EJmioSz4HBhbgTLL5LbnnH/m7BkchC3ndbciJJbfjhagAtFpt4eqLtbJhEBytAno6msGm5u97oZcGE6CR2NPIThB/VCV3TfRWIfM8Zmjf/+Z8AYXYF+0LyDpStzrOtm+WPmZs9wZhbI6uIpT05QoJkA7zk6937nCBp7JzP+KXaiIFzVhrASh3ipNx6YuieCarWYIJg2FWTYEqhra0srp92YAi0mVcO4Vkd0NYwiA3De1i5IW2ol8bxfmXBuT7mbbRFuWWdKaXhPrOonYmYhyqsyOrK2sfo6JF27F1ZRNkQ4b1fMXasbjoWjSc5g0j5eaE2wBfyAylWs+zmN17GyZSToTRNDBJDJhIlw7K7tI5SEtIjLG0FPFFUVvxJ8UfXgDEvOM4vOa1WHB2K7p2+yhW9wol/2jHHFh2In/wPlefMejY1qhvu1MAxNOrSHk8RrRapSGPktRr5w/IrSaLtW5BRcKs/06Y/2SPoFypyc8zJDJ5cAI14iGkZ1psM2K2aTL7QXSxXFUp7oTMLOw6gGtMu1U7o6g85q345ZUNdPfiSgT7SRo/aYFIiI7eNmsIfuTxzp+XNJlPjLsyPREVyMZesEG+TdfnHUwCZeFXbnY/+agQs81zRSFQWe2mXCKUV6vyLcWey/bD9+KK5nFVLZkiMtNcRtddjj5l4awoIoCmRWd8FoiOuLuk4v3y0JxD+xqYtHikdHDftdHgrx0Lo8Zlq4JDzlOJ6qbJuoEpzjyT39fqpdLromj7fI9it1BEbgdEZrdsjFPPg4AFI0I4+xmqRTm5FQ4yqIsEOX5nWL/tYSeOtBvhTjc+0awy4yAyXI7v3qFBvxcw1fNxJErn+cIj0cPPaQVx1nIEIobXXIpFaxzpelztMkHbfABv6BOZ8YKa5cRKjaemx+O4HqTHJw/w+VwArtRGquZV77hc+tjlLVL1omNlTqoMx0fU1UVQtLnjEyfOBvB5SjCLhp/EQbNamw1A8OT/hTgXcrEGP0wPEZR2VbptY8T2vh31wT4DdHV4PFRRF+WOXBLhe2repTS2S0vN8avrnVfPmFwg5pa8pr6d+Okq3FJkIYeNMkxGfozazQfq/sKMUQAbqqMrV/md+/scuTu9dc2ByN/AN6TqoFfMJ9yk2AlwKUa8s8WLvMx521TO8GzG+bkZlRvwgmw3tol5nb8Ce6/9tBf3SC06fXRcMEb59K7F7f6RnXLeotlESDg8Yp5+zCAoEBaQ0fSb/Oek4vllOGNadxFIBmJHmJ7YlSMQVwQ8fPZJNBhmBHR4vL42NWmsxbztRO6ACuvGaNdW9kar+dXI9MRZ0UWOfrLcSOGI9W4myIdOZzs+5MjTNserM+LTPgtmsxk7NGS6mcUZMuFFGopYRDt2IeleUJQNMGBaXwqFlNIUHG1wd3WHkHZI+CTGeYdAvdgTgzZVkp6xOYBsM2EOxcWyhRQspIlzjaC1kxED3WS111dPloUl7KlODaQFv9yf3kBWlCtYVtxAK2yCByLG3qOXyRGQwPOotGgy1h1r3PDHII8W0zCbYIEzHQOf4iuiYC0qZOGpZzJY3OkbC8WNy2JUE+8orsXMUEWqxh9WrlSxiT/Mrt3nZppgD9oZE1oR76YCFDhjg1A6I9hRJGTtD3vKtIwLeSNAllGf76n9JFvbZ5XLgZ+ynsRNbkXJ14fbfG6V1vcGMVSQkzxAvnL6jNzkWLkLxWY6R5md092p9C4go2IJS2udfQUUThkOG5s4OUH+eVQBNoNh7v2xudO7/bg7jNnU69ip6zXN5pA/Dj/+neXoEd5tin55/YQPWD3z6A9WY1qTrB/viusa2ISl6dI5zv01FmMfwj5mpqQH6lhYTnE6DS6kqYOinQXoqDLqPJPI0A0SYAHVR0nq8e/QGjPeafxxVE4wd1gSgbQGcwtcIbgZvfZaFoZxyKfu7dV399kEZ0zm2s7L0X67GU0w56c9YcRxyloE12nfKCtR88pVJ/XXNRStcZb6975dutVL3/ad8oHWy1X0MimbkFKZFqf3hMZ9E6GIQezYWofB9QzE1JCCwxahYZbARRKsiOxlH8Rzuglz+pIh3RIwj+XiCuIomHBb4UXf/1cPmDGDh7UMt841WlnlpzvDSBNgE6ZfVTdG8mJRLbqomneV3r2VP6XXjVsAah/m+3HCdgAAPd28wvJRA2hAAHHOcWqAQDl1+7vscRn+wIAAAAABFla"))
assert hashlib.sha256(code).hexdigest() == "43c7b8e4132f1fa6ef3eb75720d98a003e4de3ac211b21eea6e507448d2ae1d4", "embedded campaign_llm.py is damaged"
open(f"{WORK}/MLF/bench/campaign_llm.py", "wb").write(code)

os.makedirs(f"{WORK}/results", exist_ok=True)
base = ["--chat-model", "qwen2.5:7b", "--out", f"{WORK}/results/campaign", "--url", URL, "--cache", f"{WORK}/cache.sqlite"]
SYSTEMS = ["--systems", "lww_repeat10_block,mlf_trust,mlf_trust_reward,record,record_0.9,rate"]
conditions = [[], ["--error", "0.1", "--confirm", "0.5"]]
jobs = [["--seed", str(seed), *condition, *SYSTEMS] for condition in conditions for seed in range(5)]
failed = []
with open(f"{WORK}/results/e5.log", "w") as log:
    for n, job in enumerate(jobs):
        code = "not run"
        for attempt in range(3):  # a hung Ollama request ends a job; the cache keeps finished calls
            left = HOURS * 3600 - (time.time() - started)
            if left < 60:
                break
            print("==", job, "attempt", attempt, file=log, flush=True)
            try:
                code = subprocess.run([sys.executable, "-u", "bench/campaign_llm.py", *job, *base], cwd=f"{WORK}/MLF", env=dict(os.environ, PYTHONUNBUFFERED="1"),
                                      stdout=log, stderr=subprocess.STDOUT, timeout=min(left, 3600)).returncode
            except subprocess.TimeoutExpired:
                code = "timeout"
            print("== exit", code, file=log, flush=True)
            if code == 0:
                break
        failed += [job] if code != 0 else []
        print(f"[{(time.time() - started) / 60:.0f} min] job {n + 1}/{len(jobs)} exit {code}", job, flush=True)
text = open(f"{WORK}/results/e5.log", errors="replace").read().replace("\r", "\n")
print("\n".join(line[:300] for line in text.splitlines() if "held" in line or "stream items" in line or "Traceback" in line))
print("failed jobs:", failed)
shutil.make_archive(f"{WORK}/e5_results", "zip", f"{WORK}/results")
print("e5_results.zip written", flush=True)
