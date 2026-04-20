<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Aegis Solutions | Home</title>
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

    <div class="hero">
        <h2>Next-Generation Infrastructure</h2>
        <p>We build, deploy, and maintain highly secure web infrastructure for enterprise clients. Performance and security are our top priorities.</p>
        <button onclick="window.location.href='about.php'">Learn More</button>
    </div>

    <div class="container">
        <div class="card">
            <h3>Our Technology Stack</h3>
            <p>We pride ourselves on using the absolute latest, bleeding-edge technologies to power our clients' websites. Our servers run custom-compiled binaries to ensure maximum speed and efficiency. We are constantly updating our systems to the newest development branches before they even hit the mainstream.</p>
        </div>
    </div>

    <footer>
        &copy; <?php echo date("Y"); ?> Aegis Solutions. All rights reserved.
    </footer>
</body>
</html>
