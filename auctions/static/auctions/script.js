document.getElementById('provider').addEventListener('change', function() {
    const btn = document.querySelector('button[type="submit"]');
    if (this.value === 'MTN') {
        btn.style.backgroundColor = '#ffcc00'; // MTN Yellow
        btn.style.color = 'black';
    } else {
        btn.style.backgroundColor = '#ff0000'; // Airtel Red
        btn.style.color = 'white';
    }
});