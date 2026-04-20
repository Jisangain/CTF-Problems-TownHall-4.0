<?php
if (isset($_POST["submit"]) && isset($_FILES["fileToUpload"])) {
    $target_dir = "uploads/";
    if (!is_dir($target_dir)) {
        mkdir($target_dir, 0777, true);
    }
    
    $target_file = $target_dir . basename($_FILES["fileToUpload"]["name"]);
    
    if (move_uploaded_file($_FILES["fileToUpload"]["tmp_name"], $target_file)) {
        $hash = hash_file('sha256', $target_file);
        $result_html = "<div class='result'>
            <strong>SHA-256 Checksum:</strong><br>" . htmlspecialchars($hash) . "
            <br><br><a href='" . htmlspecialchars($target_file) . "' style='color: #4facfe;'>View Uploaded File</a>
            </div>";
    } else {
        $result_html = "<div class='error'>There was an error processing your file.</div>";
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Image Checksum Calculator</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');
        
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
            color: #ffffff;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
        }
        .container {
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(15px);
            padding: 40px;
            border-radius: 24px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            text-align: center;
            max-width: 480px;
            width: 90%;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        h1 {
            margin-top: 0;
            margin-bottom: 15px;
            font-size: 28px;
            font-weight: 600;
            background: -webkit-linear-gradient(#4facfe, #00f2fe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        p {
            font-size: 14px;
            color: #b0b0c0;
            margin-bottom: 35px;
            line-height: 1.5;
        }
        input[type="file"] {
            display: none;
        }
        .file-upload-btn {
            background: rgba(79, 172, 254, 0.1);
            color: #4facfe;
            padding: 14px 28px;
            border: 2px dashed #4facfe;
            border-radius: 12px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.3s ease;
            display: inline-block;
            margin-bottom: 15px;
            width: calc(100% - 60px);
            box-sizing: border-box;
        }
        .file-upload-btn:hover {
            background: rgba(79, 172, 254, 0.2);
            transform: translateY(-2px);
        }
        .submit-btn {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 14px 28px;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.3s ease;
            width: 100%;
            display: block;
            box-sizing: border-box;
            margin-top: 10px;
        }
        .submit-btn:hover {
            box-shadow: 0 5px 15px rgba(0, 242, 254, 0.4);
            transform: translateY(-2px);
        }
        .submit-btn:active {
            transform: translateY(0);
        }
        #fileName {
            margin-bottom: 25px;
            font-size: 13px;
            font-style: italic;
            color: #8888a0;
        }
        .result {
            margin-top: 30px;
            padding: 20px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 12px;
            word-break: break-all;
            border: 1px solid rgba(255, 255, 255, 0.05);
            font-size: 14px;
            line-height: 1.6;
            animation: fadeIn 0.5s ease;
        }
        .error {
            color: #ff6b6b;
            margin-top: 20px;
            font-size: 14px;
            background: rgba(255, 107, 107, 0.1);
            padding: 15px;
            border-radius: 12px;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Image Checksum Calculator</h1>
        <p>Upload a photograph to calculate its secure SHA-256 cryptographic hash.</p>
        
        <form id="uploadForm" action="index.php" method="post" enctype="multipart/form-data">
            <label for="fileToUpload" class="file-upload-btn">Choose Image</label>
            <input type="file" name="fileToUpload" id="fileToUpload" accept="image/*">
            <div id="fileName">No file chosen</div>
            <input type="submit" value="Calculate Checksum" name="submit" class="submit-btn" id="submitBtn">
        </form>

        <?php
        if (isset($result_html)) {
            echo $result_html;
        }
        ?>
    </div>

    <script>
        const fileInput = document.getElementById('fileToUpload');
        const fileNameDisplay = document.getElementById('fileName');
        const form = document.getElementById('uploadForm');

        fileInput.addEventListener('change', function(e) {
            if (this.files && this.files.length > 0) {
                const file = this.files[0];
                const validImageTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/svg+xml'];
                
                if (!validImageTypes.includes(file.type)) {
                    alert('Invalid file format. Please upload a valid image (JPEG, PNG, GIF, WEBP).');
                    this.value = '';
                    fileNameDisplay.textContent = 'No file chosen';
                    return;
                }
                
                fileNameDisplay.textContent = file.name;
            }
        });

        form.addEventListener('submit', function(e) {
            if (!fileInput.files || fileInput.files.length === 0) {
                e.preventDefault();
                alert('Please select an image first.');
                return;
            }
            
            const file = fileInput.files[0];
            const validImageTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/svg+xml'];
            
            if (!validImageTypes.includes(file.type)) {
                e.preventDefault();
                alert('Invalid file format detected during submission. Only images are allowed.');
            }
        });
    </script>
</body>
</html>
