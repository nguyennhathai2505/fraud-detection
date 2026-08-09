@extends('layouts.app')

@section('content')
    <div class="max-w-7xl mx-auto">
        <h1 class="text-2xl font-bold mb-6">📊 Kết quả dự đoán</h1>
        <div class="bg-white rounded shadow overflow-hidden">
            <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50">
                    <tr>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Dòng</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Dự đoán</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Xác suất gian lận</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-gray-200">
                    @foreach ($results as $row)
                    <tr>
                        <td class="px-6 py-4">{{ $row['row'] }}</td>
                        <td class="px-6 py-4">
                            <span class="px-2 py-1 rounded text-white text-sm {{ $row['prediction'] == 1 ? 'bg-red-500' : 'bg-green-500' }}">
                                {{ $row['prediction'] == 1 ? '⚠️ Gian lận' : '✅ Bình thường' }}
                            </span>
                        </td>
                        <td class="px-6 py-4">{{ number_format($row['fraud_probability'] * 100, 2) }}%</td>
                    </tr>
                    @endforeach
                </tbody>
            </table>
        </div>
        <div class="mt-6">
            <a href="{{ route('upload.form') }}" class="bg-blue-500 text-white px-4 py-2 rounded">📂 Upload lại file khác</a>
        </div>
    </div>
@endsection