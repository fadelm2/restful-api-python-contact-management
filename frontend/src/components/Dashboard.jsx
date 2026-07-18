import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';

const Dashboard = () => {
  const { user, logout, authFetch } = useAuth();
  const [contacts, setContacts] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Modal State
  const [showModal, setShowModal] = useState(false);
  const [modalMode, setModalMode] = useState('add'); // 'add' | 'edit'
  const [currentContactId, setCurrentContactId] = useState(null);
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    address: '',
  });

  // Fetch contacts
  const fetchContacts = async (query = '') => {
    setLoading(true);
    try {
      const url = query ? `/contacts?name=${encodeURIComponent(query)}` : '/contacts';
      const response = await authFetch(url);
      const resBody = await response.json();
      if (response.ok) {
        setContacts(resBody.data || []);
      } else {
        setError(resBody.errors || 'Failed to fetch contacts');
      }
    } catch (err) {
      setError(err.message || 'Something went wrong while loading contacts');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchContacts(search);
  }, [search]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const openAddModal = () => {
    setModalMode('add');
    setFormData({ first_name: '', last_name: '', email: '', phone: '', address: '' });
    setCurrentContactId(null);
    setShowModal(true);
  };

  const openEditModal = (contact) => {
    setModalMode('edit');
    setFormData({
      first_name: contact.first_name,
      last_name: contact.last_name || '',
      email: contact.email || '',
      phone: contact.phone || '',
      address: contact.addresses?.[0]?.street || '',
    });
    setCurrentContactId(contact.id);
    setShowModal(true);
  };

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    if (!formData.first_name.trim()) return;

    try {
      let response;
      const contactPayload = {
        first_name: formData.first_name,
        last_name: formData.last_name,
        email: formData.email || null,
        phone: formData.phone || null
      };

      if (modalMode === 'add') {
        response = await authFetch('/contacts', {
          method: 'POST',
          body: JSON.stringify(contactPayload),
        });
        
        if (response.ok && formData.address.trim()) {
          const resJson = await response.json();
          const newContactId = resJson.data.id;
          
          // Create nested address
          await authFetch(`/contacts/${newContactId}/addresses`, {
            method: 'POST',
            body: JSON.stringify({
              street: formData.address,
              city: 'Jakarta',
              province: 'DKI Jakarta',
              postal_code: '12345',
              country: 'Indonesia'
            })
          });
        }
      } else {
        response = await authFetch(`/contacts/${currentContactId}`, {
          method: 'PUT',
          body: JSON.stringify(contactPayload),
        });
        
        if (response.ok && formData.address.trim()) {
          const resJson = await response.json();
          const contactData = resJson.data;
          
          if (contactData.addresses && contactData.addresses.length > 0) {
            // Update existing address
            const addressId = contactData.addresses[0].id;
            await authFetch(`/contacts/${currentContactId}/addresses/${addressId}`, {
              method: 'PUT',
              body: JSON.stringify({
                street: formData.address,
                city: contactData.addresses[0].city || 'Jakarta',
                province: contactData.addresses[0].province || 'DKI Jakarta',
                postal_code: contactData.addresses[0].postal_code || '12345',
                country: contactData.addresses[0].country || 'Indonesia'
              })
            });
          } else {
            // Create address
            await authFetch(`/contacts/${currentContactId}/addresses`, {
              method: 'POST',
              body: JSON.stringify({
                street: formData.address,
                city: 'Jakarta',
                province: 'DKI Jakarta',
                postal_code: '12345',
                country: 'Indonesia'
              })
            });
          }
        }
      }

      if (response.ok) {
        setShowModal(false);
        fetchContacts(search);
      } else {
        const resData = await response.json();
        alert(resData.errors || 'Error saving contact');
      }
    } catch (err) {
      alert(err.message);
    }
  };

  const handleDeleteContact = async (id, name) => {
    if (!window.confirm(`Are you sure you want to delete ${name}?`)) return;

    try {
      const response = await authFetch(`/contacts/${id}`, {
        method: 'DELETE',
      });
      if (response.ok) {
        setContacts((prev) => prev.filter((c) => c.id !== id));
      } else {
        const resBody = await response.json();
        alert(resBody.errors || 'Failed to delete contact');
      }
    } catch (err) {
      alert(err.message);
    }
  };

  return (
    <div className="dashboard-layout">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-logo">
          <span className="logo-icon">👤</span>
          <h1>ContactHub</h1>
        </div>
        <div className="user-profile">
          <span className="user-email">{user?.email}</span>
          <button onClick={logout} className="btn-secondary">
            Logout
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="dashboard-main">
        <div className="dashboard-controls">
          <div className="search-box">
            <span className="search-icon">🔍</span>
            <input
              type="text"
              placeholder="Search contacts by name..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <button onClick={openAddModal} className="btn-primary add-btn">
            + New Contact
          </button>
        </div>

        {error && <div className="error-alert">{error}</div>}

        {loading ? (
          <div className="skeleton-grid">
            {[1, 2, 3].map((n) => (
              <div key={n} className="skeleton-card"></div>
            ))}
          </div>
        ) : contacts.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">📂</div>
            <h3>No contacts found</h3>
            <p>
              {search
                ? 'Try searching with different keywords.'
                : "Get started by creating your first contact using the '+ New Contact' button."}
            </p>
          </div>
        ) : (
          <div className="contacts-grid">
            {contacts.map((contact) => {
              const displayName = `${contact.first_name} ${contact.last_name || ''}`.trim();
              const addressStreet = contact.addresses?.[0]?.street || '';
              return (
                <div key={contact.id} className="contact-card">
                  <div className="contact-avatar">
                    {displayName.charAt(0).toUpperCase()}
                  </div>
                  <div className="contact-details">
                    <h3>{displayName}</h3>
                    {contact.email && (
                      <p className="contact-info">
                        <span className="info-icon">✉️</span> {contact.email}
                      </p>
                    )}
                    {contact.phone && (
                      <p className="contact-info">
                        <span className="info-icon">📞</span> {contact.phone}
                      </p>
                    )}
                    {addressStreet && (
                      <p className="contact-info">
                        <span className="info-icon">📍</span> {addressStreet}
                      </p>
                    )}
                  </div>
                  <div className="contact-actions">
                    <button
                      onClick={() => openEditModal(contact)}
                      className="btn-action edit"
                      title="Edit Contact"
                    >
                      ✏️
                    </button>
                    <button
                      onClick={() => handleDeleteContact(contact.id, displayName)}
                      className="btn-action delete"
                      title="Delete Contact"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </main>

      {/* Add / Edit Contact Modal */}
      {showModal && (
        <div className="modal-overlay">
          <div className="modal-content glassmorphism animate-fade-in">
            <div className="modal-header">
              <h2>{modalMode === 'add' ? 'Create Contact' : 'Edit Contact'}</h2>
              <button onClick={() => setShowModal(false)} className="close-btn">
                &times;
              </button>
            </div>
            <form onSubmit={handleFormSubmit} className="modal-form">
              <div style={{ display: 'flex', gap: '16px' }}>
                <div className="form-group" style={{ flex: 1 }}>
                  <label>First Name *</label>
                  <input
                    type="text"
                    name="first_name"
                    value={formData.first_name}
                    onChange={handleInputChange}
                    placeholder="e.g. John"
                    required
                  />
                </div>
                <div className="form-group" style={{ flex: 1 }}>
                  <label>Last Name</label>
                  <input
                    type="text"
                    name="last_name"
                    value={formData.last_name}
                    onChange={handleInputChange}
                    placeholder="e.g. Doe"
                  />
                </div>
              </div>

              <div className="form-group">
                <label>Email Address</label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  placeholder="e.g. john@example.com"
                />
              </div>

              <div className="form-group">
                <label>Phone Number</label>
                <input
                  type="tel"
                  name="phone"
                  value={formData.phone}
                  onChange={handleInputChange}
                  placeholder="e.g. +628123456789"
                />
              </div>

              <div className="form-group">
                <label>Street Address</label>
                <input
                  type="text"
                  name="address"
                  value={formData.address}
                  onChange={handleInputChange}
                  placeholder="e.g. Jl. Mangga No. 12"
                />
              </div>

              <div className="modal-footer">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  {modalMode === 'add' ? 'Add Contact' : 'Save Changes'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
