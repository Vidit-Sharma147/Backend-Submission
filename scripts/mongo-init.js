// MongoDB initialization script
// This script runs when the MongoDB container starts

// Switch to the master_db database
db = db.getSiblingDB('master_db');

// Create the organizations collection if it doesn't exist
db.createCollection('organizations', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['organization_name', 'collection_name', 'admin', 'created_at'],
      properties: {
        _id: {
          bsonType: 'objectId',
          description: 'Unique identifier for the organization'
        },
        organization_name: {
          bsonType: 'string',
          description: 'Unique organization name'
        },
        collection_name: {
          bsonType: 'string',
          description: 'MongoDB collection name for the organization (org_<name>)'
        },
        connection: {
          bsonType: ['null', 'object'],
          description: 'Connection details (reserved for future use)'
        },
        admin: {
          bsonType: 'object',
          required: ['email', 'password_hash', 'created_at'],
          properties: {
            _id: {
              bsonType: 'objectId',
              description: 'Admin user ID'
            },
            email: {
              bsonType: 'string',
              description: 'Admin email address'
            },
            password_hash: {
              bsonType: 'string',
              description: 'Bcrypt hashed password'
            },
            created_at: {
              bsonType: 'date',
              description: 'Admin creation timestamp'
            }
          }
        },
        created_at: {
          bsonType: 'date',
          description: 'Organization creation timestamp'
        }
      }
    }
  }
});

// Create indexes for performance
db.organizations.createIndex({ 'organization_name': 1 }, { unique: true });
db.organizations.createIndex({ 'admin.email': 1 });
db.organizations.createIndex({ 'created_at': -1 });

print('MongoDB initialization complete: master_db.organizations collection created with indexes');
