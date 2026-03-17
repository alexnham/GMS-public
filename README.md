# GMS Public Repository — Good Morning Solana

Overview
--------

GMS (Good Morning Solana) is a full‑stack project demonstrating a React frontend that interacts with a Python backend and includes a Rust-based Solana contract. It allows users to setup morning texts to track their wallet's asset amount.

This repository includes a web client, a Python server, and Solana Rust code for blockchain.

Key Features
------------
- React-based client with WalletConnect integration.
- Lightweight Python server exposing simple endpoints (see `server/server.py`).
- Solana playground code in Rust for on‑chain/state.


Prerequisites
-------------
- Node.js (16+ recommended) and npm or yarn for the client.
- Python 3.8+ and `pip` for the server.
- Rust toolchain and Solana CLI for contract connections.

Quick start — development
-------------------------

1) Start the Python server

```bash
cd server
python3 -m venv .venv        # optional but recommended
source .venv/bin/activate    # macOS / Linux
pip install -r requirements.txt
python server.py
```

2) Start the React client

```bash
cd client
npm install
npm start
```

Open the client in your browser (usually http://localhost:3000) and the server endpoints run on the port configured inside `server/server.py`.

Build for production
--------------------

```bash
cd client
npm run build

# serve the generated files (examples)
# place the `client/build` output into a static host, or use the existing `server` to serve static files.
```


Solana playground
-----------------
The `solana_playground_code/` folder contains Rust used for blockchain contracts. To compile/run those you need the Rust toolchain and Solana toolset; follow the standard Solana/Rust setup guides.


