const express = require('express');
const multer = require('multer');
const cors = require('cors');
const fs = require('fs');
const axios = require('axios');
const FormData = require('form-data');

const app = express();

app.use(cors());
app.use(express.static('../client'));
app.use(express.json());
const uploadsingle = multer({dest:"uploads/"}).single('audio');
const upload = multer({dest:"uploads/"});
app.post('/upload', uploadsingle, async (req, res) => {
    if (!req.file) {
        return res.status(400).send('No file uploaded.');
    }
    const formData = new FormData();
    formData.append(
      "audio",
      fs.createReadStream(req.file.path),
      req.file.originalname
    );
    await axios.post("http://localhost:5000/upload", formData, {
      headers: formData.getHeaders()
    });

    res.send("Audio forwarded to Python");
  });
    

app.listen(3000, () => {
    console.log('Server is running on port 3000');
});
