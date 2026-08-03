<!DOCTYPE html>
<html>
<head>
    <title>Kết quả dự đoán</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 50px; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: center; }
        th { background-color: #f2f2f2; }
        .fraud { color: red; font-weight: bold; }
        .normal { color: green; }
    </style>
</head>
<body>
    <h1>📊 Kết quả dự đoán</h1>
    <table>
        <tr>
            <th>Dòng</th>
            <th>Dự đoán</th>
            <th>Xác suất gian lận</th>
        </tr>
        @foreach ($results as $row)
        <tr>
            <td>{{ $row['row'] }}</td>
            <td class="{{ $row['prediction'] == 1 ? 'fraud' : 'normal' }}">
                {{ $row['prediction'] == 1 ? '⚠️ Gian lận' : '✅ Bình thường' }}
            </td>
            <td>{{ number_format($row['fraud_probability'] * 100, 2) }}%</td>
        </tr>
        @endforeach
    </table>
    <br>
    <a href="{{ route('upload.form') }}">📂 Upload lại file khác</a>
</body>
</html>