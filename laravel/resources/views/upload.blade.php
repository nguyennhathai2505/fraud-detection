<!DOCTYPE html>
<html>
<head>
    <title>Upload CSV</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 50px; }
        .container { max-width: 500px; margin: auto; padding: 20px; border: 1px solid #ccc; border-radius: 5px; }
        .error { color: red; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📤 Upload CSV File</h1>
        @if ($errors->any())
            <div class="error">{{ $errors->first() }}</div>
        @endif
        <form action="{{ route('upload.submit') }}" method="post" enctype="multipart/form-data">
            @csrf
            <input type="file" name="file" accept=".csv" required>
            <button type="submit">🔍 Dự đoán</button>
        </form>
    </div>
</body>
</html>