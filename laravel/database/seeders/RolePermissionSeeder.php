<?php

namespace Database\Seeders;

use Illuminate\Database\Console\Seeds\WithoutModelEvents;
use Illuminate\Database\Seeder;
use Spatie\Permission\PermissionRegistrar;
use Spatie\Permission\Models\Role;
use Spatie\Permission\Models\Permission;
use App\Models\User;
use Illuminate\Support\Facades\DB;


class RolePermissionSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        //

        app()[PermissionRegistrar::class]->forgetCachedPermissions();


        $permissions = [
            'view all transactions',
            'view own transactions',
            'manage users',
            'give feedback',
            'view dashboard'
        ];

        foreach($permissions as $p){
            Permission::create([
                'name'=>$p
            ]);
        }

        // create roles
        $adminRole =  Role::create([
            'name'=>'admin',

        ]);
        $adminRole->givePermissionTo(Permission::all());

        // create analyst role

        $analystRole = Role::create([
            'name'=>'analyst'
        ]);
        $analystRole->givePermissionTo([
            'view own transactions', 'give feedback', 'view dashboard'
        ]);


        // tao admin mac dinh

        $admin = User::create([
            'name'=>'Admin',
            'email'=>'admin@gmail.com',
            'password'=>bcrypt('password123'),
        ]);
        $admin->assignRole('admin');

        $analyst = User::create([
            'name'=>'Analyst',
            'email'=>"analyst@gmail.com",
            'password'=>bcrypt('password123')
            
        ]);

        $analyst->assignRole('analyst');
    }
}
