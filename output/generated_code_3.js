{
  _id: ObjectId,
  name: String,
  description: String,
  version: String,
  category: String,
  path: String,
  icon: String,
  status: String(active/inactive),
  createdBy: ObjectId(ref: User),
  createdAt: Date,
  updatedAt: Date
}