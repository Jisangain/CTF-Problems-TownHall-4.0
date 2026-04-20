<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Aegis Solutions | Contact</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <nav>
            <h1>Aegis<span>Solutions</span></h1>
            <ul>
                <li><a href="index.php">Home</a></li>
                <li><a href="about.php">About</a></li>
                <li><a href="contact.php">Contact</a></li>
            </ul>
        </nav>
    </header>

    <div class="container">
        <div class="card">
            <h3>Get in Touch</h3>
            <p>Interested in migrating your infrastructure to our proprietary stack? Reach out below.</p>
            <br>
            <form action="contact.php" method="POST">
                <div class="form-group">
                    <label for="name">Name</label>
                    <input type="text" id="name" name="name" placeholder="John Doe">
                </div>
                <div class="form-group">
                    <label for="email">Email</label>
                    <input type="email" id="email" name="email" placeholder="john@example.com">
                </div>
                <div class="form-group">
                    <label for="message">Message</label>
                    <textarea id="message" name="message" rows="5" placeholder="How can we help you?"></textarea>
                </div>
                <button type="submit">Send Message</button>
            </form>
            
            <?php
            if ($_SERVER['REQUEST_METHOD'] === 'POST') {
                echo "<p style='color: green; margin-top: 15px;'>Thank you for your message. Our team will review it shortly.</p>";
            }
            ?>
        </div>
    </div>

    <footer>
        &copy; <?php echo date("Y"); ?> Aegis Solutions. All rights reserved.
    </footer>
</body>
</html>
