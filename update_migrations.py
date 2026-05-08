#!/usr/bin/env python3
"""
FreeWork DZ - Migration File Updater
EXACTLY matching your DOCX file
"""

import os
import re

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.FAIL}✗ {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.WARNING}⚠ {msg}{Colors.END}")

def print_header(msg):
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}  {msg}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*60}{Colors.END}\n")

# ============================================================================
# MIGRATION CONTENTS - EXACTLY FROM YOUR DOCX FILE
# ============================================================================

MIGRATION_CONTENTS = {
    'utilisateurs': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('utilisateurs', function (Blueprint $table) {
            $table->id();
            $table->string('nom');
            $table->string('email')->unique();
            $table->string('mot_de_passe');
            $table->enum('role', ['client', 'freelancer', 'admin'])->default('client');
            $table->date('date_inscription')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('utilisateurs');
    }
};''',

    'clients': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('clients', function (Blueprint $table) {
            $table->id();
            $table->foreignId('utilisateur_id')
                  ->constrained('utilisateurs')
                  ->onDelete('cascade');
            $table->string('prenom')->nullable();
            $table->string('num_tel')->nullable();
            $table->string('adresse')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('clients');
    }
};''',

    'freelancers': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('freelancers', function (Blueprint $table) {
            $table->id();
            $table->foreignId('utilisateur_id')
                  ->constrained('utilisateurs')
                  ->onDelete('cascade');
            $table->text('portfolio')->nullable();
            $table->float('note_moyenne')->default(0);
            $table->string('photo_profil')->nullable();
            $table->text('bio')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('freelancers');
    }
};''',

    'administrateurs': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('administrateurs', function (Blueprint $table) {
            $table->id();
            $table->foreignId('utilisateur_id')
                  ->constrained('utilisateurs')
                  ->onDelete('cascade');
            $table->string('fonction')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('administrateurs');
    }
};''',

    'specialites': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('specialites', function (Blueprint $table) {
            $table->id();
            $table->string('nom_specialite');
            $table->string('description')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('specialites');
    }
};''',

    'freelancer_specialites': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('freelancer_specialites', function (Blueprint $table) {
            $table->id();
            $table->foreignId('freelancer_id')
                  ->constrained('freelancers')
                  ->onDelete('cascade');
            $table->foreignId('specialite_id')
                  ->constrained('specialites')
                  ->onDelete('cascade');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('freelancer_specialites');
    }
};''',

    'demandes': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('demandes', function (Blueprint $table) {
            $table->id();
            $table->foreignId('client_id')
                  ->constrained('clients')
                  ->onDelete('cascade');
            $table->text('description');
            $table->date('date_publication');
            $table->date('deadline')->nullable();
            $table->decimal('budget', 10, 2)->nullable();
            $table->date('date_expiration')->nullable();
            $table->enum('statut', ['ouverte', 'en_cours', 'fermee'])->default('ouverte');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('demandes');
    }
};''',

    'services': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('services', function (Blueprint $table) {
            $table->id();
            $table->string('nom_service');
            $table->string('description')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('services');
    }
};''',

    'propositions': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('propositions', function (Blueprint $table) {
            $table->id();
            $table->foreignId('freelancer_id')
                  ->constrained('freelancers')
                  ->onDelete('cascade');
            $table->foreignId('demande_id')
                  ->constrained('demandes')
                  ->onDelete('cascade');
            $table->date('date_proposition');
            $table->boolean('accepted')->default(false);
            $table->text('message')->nullable();
            $table->decimal('prix_propose', 10, 2)->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('propositions');
    }
};''',

    'abonnement_freelancers': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('abonnement_freelancers', function (Blueprint $table) {
            $table->id();
            $table->foreignId('freelancer_id')
                  ->constrained('freelancers')
                  ->onDelete('cascade');
            $table->date('date_debut');
            $table->date('date_fin');
            $table->string('type_abonnement');
            $table->decimal('prix', 10, 2);
            $table->boolean('actif')->default(true);
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('abonnement_freelancers');
    }
};''',

    'abonnement_clients': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('abonnement_clients', function (Blueprint $table) {
            $table->id();
            $table->foreignId('client_id')
                  ->constrained('clients')
                  ->onDelete('cascade');
            $table->date('date_debut');
            $table->date('date_fin');
            $table->string('type_abonnement');
            $table->decimal('prix', 10, 2);
            $table->boolean('actif')->default(true);
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('abonnement_clients');
    }
};''',

    'evaluations': '''<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('evaluations', function (Blueprint $table) {
            $table->id();
            $table->foreignId('client_id')
                  ->constrained('clients')
                  ->onDelete('cascade');
            $table->foreignId('freelancer_id')
                  ->constrained('freelancers')
                  ->onDelete('cascade');
            $table->integer('note');
            $table->text('commentaire')->nullable();
            $table->date('date_evaluation');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('evaluations');
    }
};''',
}

# ============================================================================
# FILE MAPPING BASED ON YOUR EXACT FILENAMES
# ============================================================================

FILE_MAPPING = {
    '2026_03_03_021745_create_utilisateurs_table.php': 'utilisateurs',
    '2026_03_03_021756_create_clients_table.php': 'clients',
    '2026_03_03_021808_create_freelancers_table.php': 'freelancers',
    '2026_03_03_021817_create_administrateurs_table.php': 'administrateurs',
    '2026_03_03_021825_create_specialites_table.php': 'specialites',
    '2026_03_03_021834_create_freelancer_specialites_table.php': 'freelancer_specialites',
    '2026_03_03_021854_create_demandes_table.php': 'demandes',
    '2026_03_03_021904_create_services_table.php': 'services',
    '2026_03_03_021912_create_propositions_table.php': 'propositions',
    '2026_03_03_021923_create_abonnement_freelancers_table.php': 'abonnement_freelancers',
    '2026_03_03_021930_create_abonnement_clients_table.php': 'abonnement_clients',
    '2026_03_03_021937_create_evaluations_table.php': 'evaluations',
}

def update_migration_files():
    """Update all migration files with correct content"""
    
    migrations_path = r'C:\xampp\htdocs\freework-backend\database\migrations'
    
    if not os.path.exists(migrations_path):
        print_error(f"Migrations path not found: {migrations_path}")
        return
    
    print_header("UPDATING MIGRATION FILES")
    print_info(f"Looking for files in: {migrations_path}")
    
    updated_count = 0
    skipped_count = 0
    error_count = 0
    
    for filename, table_key in FILE_MAPPING.items():
        file_path = os.path.join(migrations_path, filename)
        
        if os.path.exists(file_path):
            try:
                # Create backup first
                backup_path = file_path + '.backup'
                with open(file_path, 'r', encoding='utf-8') as f:
                    original_content = f.read()
                
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(original_content)
                
                # Write new content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(MIGRATION_CONTENTS[table_key])
                
                print_success(f"Updated: {filename}")
                print_info(f"  → Backup created: {filename}.backup")
                updated_count += 1
                
            except Exception as e:
                print_error(f"Failed to update {filename}: {str(e)}")
                error_count += 1
        else:
            print_warning(f"File not found: {filename}")
            skipped_count += 1
    
    print_header("SUMMARY")
    print_success(f"Files updated: {updated_count}")
    print_info(f"Files skipped: {skipped_count}")
    if error_count > 0:
        print_error(f"Errors: {error_count}")
    
    # Handle default Laravel migrations (keep them as is)
    default_migrations = [
        '0001_01_01_000000_create_users_table.php',
        '0001_01_01_000001_create_cache_table.php',
        '0001_01_01_000002_create_jobs_table.php',
        '2026_03_03_021208_create_personal_access_tokens_table.php'
    ]
    
    print_info("\nDefault Laravel migrations (kept unchanged):")
    for default in default_migrations:
        default_path = os.path.join(migrations_path, default)
        if os.path.exists(default_path):
            print_info(f"  → {default}")

def main():
    """Main function"""
    print_header("FreeWork DZ - Migration File Updater")
    print_info("This script will update your migration files to EXACTLY match your DOCX file")
    print_warning("Backups will be created for all files (filename.php.backup)")
    
    response = input(f"{Colors.BOLD}Do you want to continue? (yes/no): {Colors.END}")
    
    if response.lower() in ['yes', 'y']:
        update_migration_files()
        print_success("\n✨ Migration files updated successfully!")
        print_info("\nNext steps:")
        print_info("1. Review the changes (check the .backup files for original content)")
        print_info("2. Run: php artisan migrate:fresh")
        print_info("3. Run: php artisan db:seed (if you have seeders)")
    else:
        print_info("Operation cancelled.")

if __name__ == "__main__":
    main()