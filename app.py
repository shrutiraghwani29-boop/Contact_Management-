
from flask import Flask, Response, render_template, request, redirect, url_for, session
from functools import wraps
import csv
import io

from audit import add_audit_log
from tenant import create_company_and_admin, get_company
from database import connect_database

from user import (
    add_user, get_all_users, update_user,
    delete_user, login_user
)

from contact import (
    add_contact, get_all_contacts, update_contact,
    delete_contact, search_contacts, filter_contacts,
    import_contacts, export_contacts
)

from tags import (
    create_tag, get_all_tags, assign_tag, view_tags
)

from custom_fields import (
    add_custom_field, get_all_custom_fields
)

from contact_custom_fields import (
    get_contact_fields, save_contact_fields
)


app = Flask(__name__)
app.secret_key = "change_this_to_a_long_random_secret_key"


# ---------------- LOGIN PROTECTION ----------------

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if 'user_id' not in session:
            return redirect(url_for('login'))

        return function(*args, **kwargs)

    return wrapper


# ---------------- ROLE PROTECTION ----------------

def role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if session.get('role') not in allowed_roles:
                return "You do not have permission.", 403

            return function(*args, **kwargs)

        return wrapper

    return decorator


# ---------------- HOME ----------------

@app.route('/')
def home():
    return render_template('index.html')


# ---------------- LOGIN ----------------

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email')
        password = request.form.get('password')

        user = login_user(email, password)

        if user:
            session.clear()

            session['user_id'] = user['user_id']
            session['tenant_id'] = user['tenant_id']
            session['user_name'] = user['user_name']
            session['role'] = user['role']

            return redirect(url_for('dashboard'))

        return "Invalid email or password!"

    return render_template('login.html')


# ---------------- REGISTRATION ----------------

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        company_name = request.form.get('company_name')
        company_email = request.form.get('company_email')
        phone = request.form.get('phone', '')
        address = request.form.get('address', '')

        user_name = request.form.get('username')
        user_email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            return "Passwords do not match!"

        result = create_company_and_admin(
            company_name,
            company_email,
            phone,
            address,
            user_name,
            user_email,
            password
        )

        if result:
            return redirect(url_for('login'))

        return "Company registration failed!"

    return render_template('register.html')


# ---------------- DASHBOARD ----------------

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')


# ---------------- LOGOUT ----------------

@app.route('/logout')
@login_required
def logout():

    session.clear()

    return redirect(url_for('login'))


# ---------------- COMPANY DETAILS ----------------

@app.route('/companies')
@login_required
def companies():

    company = get_company(session['tenant_id'])

    return render_template(
        'companies.html',
        company=company
    )


# ---------------- USERS ----------------

@app.route('/users', methods=['GET', 'POST'])
@login_required
@role_required('Admin')
def users():

    tenant_id = session['tenant_id']
    message = ""

    if request.method == 'POST':

        user_name = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')

        if role not in ['Admin', 'Member', 'Viewer']:
            return "Invalid role!"

        result = add_user(
            tenant_id,
            user_name,
            email,
            password,
            role
        )

        message = (
            "User added successfully!"
            if result else "User registration failed!"
        )

    all_users = get_all_users(tenant_id)

    return render_template(
        'users.html',
        users=all_users,
        message=message
    )


# ---------------- EDIT USER ----------------

@app.route('/edit-user/<int:user_id>', methods=['GET', 'POST'])
@login_required
@role_required('Admin')
def edit_user(user_id):

    tenant_id = session['tenant_id']

    connection = connect_database()

    if not connection:
        return "Database connection failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT * FROM users
            WHERE user_id = %s AND tenant_id = %s
        """, (user_id, tenant_id))

        user = cursor.fetchone()

        if not user:
            return "User not found!"

        if request.method == 'POST':

            user_name = request.form.get('username')
            email = request.form.get('email')
            role = request.form.get('role')

            if role not in ['Admin', 'Member', 'Viewer']:
                return "Invalid role!"

            result = update_user(
                user_id,
                tenant_id,
                user_name,
                email,
                role
            )

            if result:
                return redirect(url_for('users'))

            return "User update failed!"

        return render_template('edit_user.html', user=user)

    finally:
        cursor.close()
        connection.close()


# ---------------- DELETE USER ----------------

@app.route('/delete-user/<int:user_id>', methods=['POST'])
@login_required
@role_required('Admin')
def delete_user_route(user_id):

    result = delete_user(
        user_id,
        session['tenant_id']
    )

    if result:
        return redirect(url_for('users'))

    return "User deletion failed!"


# ---------------- CONTACTS ----------------

@app.route('/contacts', methods=['GET', 'POST'])
@login_required
def contacts():

    tenant_id = session['tenant_id']

    if request.method == 'POST':

        if session['role'] not in ['Admin', 'Member']:
            return "You are not allowed to add contacts.", 403

        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        company = request.form.get('company')

        new_contact_id = add_contact(
            tenant_id,
            first_name,
            last_name,
            email,
            phone,
            company
        )

        if new_contact_id:
            add_audit_log(
                new_contact_id,
                session['user_id'],
                'CREATE',
                'New contact added'
            )

        return redirect(url_for('contacts'))

    contacts_list = get_all_contacts(tenant_id)

    return render_template(
        'contact.html',
        contacts=contacts_list
    )


# ---------------- SEARCH CONTACTS ----------------

@app.route('/search-contacts', methods=['GET', 'POST'])
@login_required
def search_contacts_route():

    results = []

    if request.method == 'POST':

        search_term = request.form.get('search_term', '')

        results = search_contacts(
            search_term,
            session['tenant_id']
        )

    return render_template(
        'search_contacts.html',
        contacts=results
    )


# ---------------- FILTER CONTACTS ----------------

@app.route('/filter-contacts', methods=['GET', 'POST'])
@login_required
def filter_contacts_route():

    results = []

    if request.method == 'POST':

        company_name = request.form.get('company_name', '')

        results = filter_contacts(
            company_name,
            session['tenant_id']
        )

    return render_template(
        'filter_contacts.html',
        contacts=results
    )


# ---------------- TAGS ----------------

@app.route('/tags', methods=['GET', 'POST'])
@login_required
def tags():

    tenant_id = session['tenant_id']
    message = ""

    if request.method == 'POST':

        if session['role'] not in ['Admin', 'Member']:
            return "You cannot create tags.", 403

        tag_name = request.form.get('tag_name')

        result = create_tag(tenant_id, tag_name)

        message = (
            "Tag created successfully!"
            if result else "Tag creation failed!"
        )

    all_tags = get_all_tags(tenant_id)
    all_contacts = get_all_contacts(tenant_id)

    return render_template(
        'tags.html',
        tags=all_tags,
        contacts=all_contacts,
        message=message
    )


# ---------------- ASSIGN TAG ----------------

@app.route('/assign-tag', methods=['POST'])
@login_required
@role_required('Admin', 'Member')
def assign_tag_route():

    try:
        contact_id = int(request.form.get('contact_id'))
    except (ValueError, TypeError):
        return "Invalid contact ID!"

    tag_name = request.form.get('tag_name')

    result = assign_tag(
        contact_id,
        tag_name,
        session['tenant_id']
    )

    if result:
        return redirect(url_for('tags'))

    return "Tag assignment failed!"


# ---------------- VIEW TAGS ----------------

@app.route('/view-tags/<int:contact_id>')
@login_required
def view_contact_tags(contact_id):

    contact_tags = view_tags(
        contact_id,
        session['tenant_id']
    )

    return render_template(
        'view_tags.html',
        tags=contact_tags,
        contact_id=contact_id
    )


# ---------------- CUSTOM FIELD DEFINITIONS ----------------

@app.route('/custom-fields', methods=['GET', 'POST'])
@login_required
@role_required('Admin')
def custom_fields():

    tenant_id = session['tenant_id']
    message = ""

    if request.method == 'POST':

        field_name = request.form.get('field_name')
        field_type = request.form.get('field_type')

        result = add_custom_field(
            tenant_id,
            field_name,
            field_type
        )

        message = (
            "Custom field added successfully!"
            if result else "Custom field addition failed!"
        )

    all_fields = get_all_custom_fields(tenant_id)

    return render_template(
        'custom_field.html',
        fields=all_fields,
        message=message
    )


# ---------------- CUSTOM FIELD VALUES ----------------

@app.route('/contact-custom-fields/<int:contact_id>',
           methods=['GET', 'POST'])
@login_required
def contact_custom_fields_page(contact_id):

    tenant_id = session['tenant_id']

    if request.method == 'POST':

        if session['role'] not in ['Admin', 'Member']:
            return "You cannot edit custom fields.", 403

    connection = connect_database()

    if not connection:
        return "Database connection failed!"

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT contact_id FROM contacts
            WHERE contact_id = %s AND tenant_id = %s
        """, (contact_id, tenant_id))

        contact = cursor.fetchone()

        if not contact:
            return "Contact not found!"

    finally:
        cursor.close()
        connection.close()

    if request.method == 'POST':

        result = save_contact_fields(
            contact_id,
            tenant_id,
            request.form
        )

        if not result:
            return "Could not save custom field values."

        return redirect(url_for(
            'contact_custom_fields_page',
            contact_id=contact_id
        ))

    fields = get_contact_fields(
        contact_id,
        tenant_id
    )

    return render_template(
        'contact_custom_fields.html',
        fields=fields,
        contact_id=contact_id
    )


# ---------------- EDIT CONTACT ----------------

@app.route('/edit-contact/<int:contact_id>', methods=['GET', 'POST'])
@login_required
@role_required('Admin', 'Member')
def edit_contact(contact_id):

    tenant_id = session['tenant_id']

    connection = connect_database()

    if not connection:
        return "Database connection failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT * FROM contacts
            WHERE contact_id = %s AND tenant_id = %s
        """, (contact_id, tenant_id))

        contact = cursor.fetchone()

        if not contact:
            return "Contact not found!"

    finally:
        cursor.close()
        connection.close()

    if request.method == 'POST':

        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        company = request.form.get('company')

        result = update_contact(
            contact_id,
            tenant_id,
            first_name,
            last_name,
            email,
            phone,
            company
        )

        if result:
            add_audit_log(
                contact_id,
                session['user_id'],
                'UPDATE',
                'Contact details updated'
            )

            return redirect(url_for('contacts'))

        return "Contact update failed!"

    return render_template(
        'edit_contact.html',
        contact=contact
    )


# ---------------- DELETE CONTACT ----------------

@app.route('/delete-contact/<int:contact_id>')
@login_required
@role_required('Admin', 'Member')
def delete_contact_page(contact_id):

    tenant_id = session['tenant_id']
    user_id = session['user_id']

    connection = connect_database()

    if not connection:
        return "Database connection failed!"

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT contact_id FROM contacts
            WHERE contact_id = %s AND tenant_id = %s
        """, (contact_id, tenant_id))

        contact = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not contact:
        return "Contact not found!"

    # Record the activity before deleting the contact
    add_audit_log(
        contact_id,
        user_id,
        'DELETE',
        'Contact deleted'
    )

    result = delete_contact(contact_id, tenant_id)

    if result:
        return redirect(url_for('contacts'))

    return "Contact deletion failed!"


# ---------------- IMPORT CONTACTS ----------------

@app.route('/import-contacts', methods=['GET', 'POST'])
@login_required
@role_required('Admin', 'Member')
def import_contacts_route():

    if request.method == 'POST':

        file = request.files.get('file')

        if not file or not file.filename:
            return "Please select a CSV file!"

        result = import_contacts(
            file,
            session['tenant_id']
        )

        if result:
            return "Contacts imported successfully!"

        return "Contact import failed!"

    return render_template('import_contacts.html')


# ---------------- EXPORT CONTACTS ----------------

@app.route('/export-contacts')
@login_required
def export_contacts_route():

    data = export_contacts(session['tenant_id'])

    output = io.StringIO()

    fieldnames = [
        'first_name',
        'last_name',
        'email',
        'phone',
        'company'
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames,
        extrasaction='ignore'
    )

    writer.writeheader()
    writer.writerows(data)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition':
            'attachment; filename=contacts.csv'
        }
    )


# ---------------- AUDIT LOGS ----------------

@app.route('/audit-logs')
@login_required
@role_required('Admin')
def audit_logs():

    tenant_id = session['tenant_id']

    connection = connect_database()

    if not connection:
        return "Database connection failed!"

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                al.log_id,
                al.contact_id,
                u.user_name,
                al.action,
                al.description,
                al.created_at
            FROM audit_logs al
            JOIN users u
                ON al.user_id = u.user_id
            WHERE u.tenant_id = %s
            ORDER BY al.created_at DESC
        """, (tenant_id,))

        logs = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    return render_template(
        'audit_logs.html',
        logs=logs
    )


# ---------------- RUN APPLICATION ----------------

if __name__ == '__main__':
    app.run(debug=True)
