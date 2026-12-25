"""Starts the app in test mode (MOCK=1: fixed sample answers, no API key, no cost) and a headless Chrome."""
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

import pytest
import requests
from selenium import webdriver

ROOT = Path(__file__).resolve().parent.parent


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
    port = _free_port()
    env = {**os.environ, "MOCK": "1", "PORT": str(port)}
    server = subprocess.Popen([shutil.which("node"), "server.js"], cwd=ROOT, env=env)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(50):
            try:
                requests.get(url, timeout=2)
                break
            except requests.ConnectionError:
                time.sleep(0.2)
        else:
            pytest.fail("The app did not start")
        yield url
    finally:
        server.terminate()
        server.wait(10)


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()
