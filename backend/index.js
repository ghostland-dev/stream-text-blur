const express = require("express");
const cors = require("cors");
const { execFile } = require("child_process");
const path = require("path");

const SCRIPT = path.join(__dirname, "..", "ai_model", "main.py");

const app = express();
app.use(cors());
app.use(express.json());

app.post("/detect-blur", (req, res) => {
  execFile("python3", [SCRIPT, path.join(__dirname, "..", "input.jpg"), "-o", path.join(__dirname, "..", "output.jpg")], (error, stdout, stderr) => {
    if (error) {
      console.error(`Error: ${stderr}`);
      return res.status(500).json({ error: "AI Processing Failed" });
    }
    res.json({ message: "Detection Complete", output: stdout });
  });
});

app.listen(5000, () => console.log("Backend running on port 5000"));
